"""Cuelga cinco mandiles con simulacion de tela y guarda la malla ya caida. python telas.py <salida.npz>"""
import bpy, sys, numpy as np
NU, NV = 37, 59; LARGO = .74
def medio(v):  # medio ancho del mandil a la altura v (0 arriba, 1 abajo)
    y = v * LARGO; k = np.clip((y - .17) / .16, 0, 1); k = k * k * (3 - 2 * k); return .125 + (.265 - .125) * k
u, v = np.meshgrid(np.linspace(-1, 1, NU), np.linspace(0, 1, NV)); u, v = u.ravel(), v.ravel()
X0 = np.c_[u * medio(v), np.zeros(len(u)) - .06, -v * LARGO]
F = [(r * NU + c, (r + 1) * NU + c, (r + 1) * NU + c + 1, r * NU + c + 1) for r in range(NV - 1) for c in range(NU - 1)]
sal = {}
for n, (junta, giro, viento, seg) in enumerate([(.075, .02, .5, 1), (.068, -.03, -.4, 2), (.08, .03, .25, 3), (.07, -.015, -.6, 4), (.076, .0, .55, 5)]):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; r = np.random.default_rng(seg)
    X = X0.copy(); X[:, 1] += .006 * np.sin(X[:, 0] * 38 + r.uniform(0, 6)) * v + .004 * np.sin(X[:, 0] * 61 + r.uniform(0, 6))
    me = bpy.data.meshes.new('t'); me.from_pydata(X.tolist(), [], F); o = bpy.data.objects.new('t', me); S.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0), rotation=(np.pi / 2, 0, 0)); w = bpy.context.object; w.modifiers.new('c', 'COLLISION'); w.collision.thickness_outer = .008
    g = o.vertex_groups.new(name='p'); L, R = [0, 1], [NU - 1, NU - 2]; g.add(L + R, 1, 'REPLACE')
    # las esquinas del peto se juntan hacia el gancho, por peso
    o.shape_key_add(name='b'); k = o.shape_key_add(name='j')
    for idx, s in ((L, -1), (R, 1)):
        for i in idx: k.data[i].co = (X[i, 0] - s * (.125 - junta), -.035, X[i, 2] + s * giro * .5)
    k.value = 0; k.keyframe_insert('value', frame=1); k.value = 1; k.keyframe_insert('value', frame=30)
    m = o.modifiers.new('c', 'CLOTH'); c = m.settings; c.quality = 5; c.mass = .28; c.vertex_group_mass = 'p'; c.tension_stiffness = c.compression_stiffness = 25; c.shear_stiffness = 8; c.bending_stiffness = .35; c.air_damping = 1.5; c.tension_damping = c.compression_damping = 8
    m.collision_settings.collision_quality = 2; m.collision_settings.distance_min = .006; m.point_cache.frame_end = 110
    bpy.ops.object.effector_add(type='WIND', location=(0, -1, -.4), rotation=(-np.pi / 2, viento, 0)); e = bpy.context.object; e.field.strength = 18; e.keyframe_insert('field.strength', frame=30); e.field.strength = 0; e.keyframe_insert('field.strength', frame=60)
    import time; z = time.time()
    for f in range(1, 111):
        S.frame_set(f)
        if f in (2, 20, 110): print(f, round(time.time() - z, 1), flush=True)
    q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.array([x.co for x in q.vertices]); sal[f'p{n}'] = P; print(n, P.min(0).round(3), P.max(0).round(3), flush=True)
np.savez_compressed(sys.argv[1], uv=np.c_[(u + 1) / 2, 1 - v], u=u, v=v, nu=NU, nv=NV, **sal)
