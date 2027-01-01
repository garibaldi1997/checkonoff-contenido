"""Cocina de un restaurante chico: esquina con azulejo blanco, estufa, repisas de acero, mesa, horno con luz calida y ventana al atardecer."""
from cocinera import *
def metal(nombre='inox', col=(.56, .56, .55), rug=.30, eje=2, sucio=.5):
    m, t, b = material(nombre); L = t.links.new; c = nodo(t, 'ShaderNodeTexCoord'); mp = nodo(t, 'ShaderNodeMapping'); s = [260, 260, 260]; s[eje] = 2.2; mp.inputs['Scale'].default_value = s; L(c.outputs['Object'], mp.inputs[0]); n = nodo(t, 'ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 3; L(mp.outputs[0], n.inputs[0]); n2 = nodo(t, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 5; n2.inputs['Detail'].default_value = 8; L(c.outputs['Object'], n2.inputs[0])
    a = nodo(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); a.inputs[1].default_value = .18; a.inputs[2].default_value = rug - .16; L(n.outputs[0], a.inputs[0]); a2 = nodo(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); a2.inputs[1].default_value = .3 * sucio; L(n2.outputs[0], a2.inputs[0]); L(a.outputs[0], a2.inputs[2]); L(a2.outputs[0], b.inputs['Roughness']); bu = nodo(t, 'ShaderNodeBump'); bu.inputs['Distance'].default_value = .0004; bu.inputs['Strength'].default_value = .25; L(n.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = 1; return m
def plano(nombre, a, b, c, m, e=1.):
    """rectangulo a + u*b + v*c con UV en metros*e"""
    a, b, c = map(np.array, (a, b, c)); u, v = np.linalg.norm(b) * e, np.linalg.norm(c) * e; return malla(nombre, [a, a + b, a + b + c, a + c], [(0, 1, 2, 3)], m, [(0, 0), (u, 0), (u, v), (0, v)], False)
def caja(nombre, c, t, m, bisel=.004):
    c, t = np.array(c, float), np.array(t, float) / 2; V = [c + t * np.array([x, y, z]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; o = malla(nombre, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, liso=False)
    if bisel: b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 2
    return o
def trae(ph, nombre, pos, alto=None, giro=0, ancho=None, acuesta=False):
    """modelo glTF de Poly Haven puesto de pie en pos, con alto o ancho en metros"""
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ph}/{nombre}/{nombre}.gltf'); N = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update()
    if acuesta:
        for o in N:
            if o.parent is None: o.matrix_world = Matrix.Rotation(np.pi / 2, 4, 'X') @ o.matrix_world
        bpy.context.view_layer.update()
    P = np.array([(o.matrix_world @ Vector(c))[:] for o in N if o.type == 'MESH' for c in o.bound_box]); mn, mx = P.min(0), P.max(0); k = alto / (mx[2] - mn[2]) if alto else ancho / max(mx[0] - mn[0], mx[1] - mn[1]) if ancho else 1; e = bpy.data.objects.new(nombre + '_e', None); bpy.context.collection.objects.link(e)
    for o in N:
        if o.parent is None: o.parent = e
    ce = Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2])); e.matrix_world = Matrix.Translation(pos) @ Matrix.Rotation(np.radians(giro), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation(-ce); return [o for o in N if o.type == 'MESH']
def emite(nombre, col, f): m, t, b = material(nombre); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = f; b.inputs['Base Color'].default_value = (0, 0, 0, 1); return m
def acero_gastado(nombre, eje=2):
    """acero de cocina vieja: cepillado, rayones, escurridos de grasa y orillas opacas"""
    m = metal(nombre, (.50, .50, .485), .34, eje=eje, sucio=1); t = m.node_tree; b = t.nodes['Principled BSDF']; L = t.links.new; c = nodo(t, 'ShaderNodeTexCoord')
    def ruido(esc, det, a, z, lo, hi): mp = nodo(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = esc; L(c.outputs['Object'], mp.inputs[0]); n = nodo(t, 'ShaderNodeTexNoise'); n.inputs['Detail'].default_value = det; L(mp.outputs[0], n.inputs[0]); r = nodo(t, 'ShaderNodeMapRange'); [setattr(r.inputs[i], 'default_value', v) for i, v in ((1, a), (2, z), (3, lo), (4, hi))]; L(n.outputs[0], r.inputs[0]); return r.outputs[0]
    esc_ = ruido((26, 26, 1.6), 5, .54, .80, 0, .26); man = ruido((6, 6, 6), 9, .48, .76, 0, .38); ray = nodo(t, 'ShaderNodeTexVoronoi'); ray.feature = 'DISTANCE_TO_EDGE'; ray.inputs['Scale'].default_value = 7; mp = nodo(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5, .7, 3.1); mp.inputs['Rotation'].default_value = (.5, .3, .9); L(c.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], ray.inputs['Vector']); rr = nodo(t, 'ShaderNodeMapRange'); [setattr(rr.inputs[i], 'default_value', v) for i, v in ((1, 0), (2, .006), (3, .35), (4, 0))]; L(ray.outputs[0], rr.inputs[0])
    co = (.50, .50, .485, 1)
    for f_, k in ((esc_, (.30, .22, .14, 1)), (man, (.30, .25, .19, 1)), (rr.outputs[0], (.80, .80, .78, 1))):
        x = nodo(t, 'ShaderNodeMix', data_type='RGBA'); L(f_, x.inputs[0]); x.inputs[7].default_value = k
        if isinstance(co, tuple): x.inputs[6].default_value = co
        else: L(co, x.inputs[6])
        co = x.outputs[2]
    L(co, b.inputs['Base Color']); q = nodo(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); v = b.inputs['Roughness'].links[0].from_socket; L(man, q.inputs[0]); q.inputs[1].default_value = .35; L(v, q.inputs[2]); L(q.outputs[0], b.inputs['Roughness']); q = nodo(t, 'ShaderNodeMath', operation='SUBTRACT'); q.inputs[0].default_value = 1; L(esc_, q.inputs[1]); L(q.outputs[0], b.inputs['Metallic']); return m
def detalles_horno(y0, y1, x, oscuro):
    """costado del horno: paneles remachados, manija larga, rejilla y termometro (nada sale de la silueta)"""
    G = acero_gastado('panel'); cl = metal('cromo', (.7, .7, .68), .2, eje=1, sucio=.4); ym = (y0 + y1) / 2
    for z, h in ((1.255, .15), (1.02, .24), (.56, .58)): caja('h_panel', (x + .004, ym, z), (.008, y1 - y0 - .05, h), G, .003)
    for z in (1.315, 1.125, .915, .835, .285):
        for y in (y0 + .05, ym, y1 - .05): bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.0075, location=(x + .008, y, z)); o = bpy.context.object; o.name = 'h_remache'; o.scale.x = .5; o.data.materials.append(cl); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    for y in (y1 - .09, y1 - .43): caja('h_soporte', (x + .026, y, .76), (.045, .022, .030), cl, .004)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=.0125, depth=.40, location=(x + .048, y1 - .26, .76), rotation=(np.pi / 2, 0, 0)); o = bpy.context.object; o.name = 'h_manija'; o.data.materials.append(cl); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    for i in range(6): caja('h_rejilla', (x + .009, y1 - .26, .40 + i * .028), (.006, .30, .010), oscuro, .002)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.042, depth=.016, location=(x + .012, y1 - .15, 1.02), rotation=(0, np.pi / 2, 0)); o = bpy.context.object; o.name = 'h_termo'; o.data.materials.append(cl); w = material('caratula')[0]; w.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.78, .75, .66, 1); bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.034, depth=.018, location=(x + .013, y1 - .15, 1.02), rotation=(0, np.pi / 2, 0)); o = bpy.context.object; o.name = 'h_termo2'; o.data.materials.append(w); caja('h_aguja', (x + .024, y1 - .145, 1.028), (.002, .004, .030), oscuro, 0).rotation_euler = (0, 0, 0)
def bolillo(nombre, r):
    """pan blanco mexicano: huso con puntas, lomo inflado y la greña abierta a lo largo"""
    nu, nv = 56, 64; u = np.linspace(-1, 1, nu); th = np.linspace(0, 2 * np.pi, nv, endpoint=False); L_, W_ = .066 * r.uniform(.95, 1.05), .034 * r.uniform(.95, 1.06); V = []; cu = r.normal(0, .004)
    for a in u:
        R_ = (1 - abs(a) ** 2.6) ** .62 * (1 + .05 * np.sin(5 * a + r.uniform(0, .2))) + .10 * (1 - abs(a) ** 14)
        for q in th: s = np.sin(q); c = np.cos(q); g = np.exp(-(((q - np.pi / 2 + .22 * a) / .20) ** 2)) * max(1 - (abs(a) / .80) ** 4, 0); lab = np.exp(-((abs(q - np.pi / 2 + .22 * a) - .34) / .13) ** 2) * max(1 - (abs(a) / .85) ** 4, 0); k = R_ * W_ * (1 - .26 * g + .10 * lab); V.append((a * L_, c * k + cu * a * a * 8 * .1, max(s * k * .86, -.018) + .018))
    F = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu - 1) for j in range(nv)] + [tuple(range(nv)), tuple(range((nu - 1) * nv, nu * nv))[::-1]]; m = bpy.data.materials.get('corteza')
    if not m:
        m, t, b = material('corteza'); LK = t.links.new; at = nodo(t, 'ShaderNodeAttribute'); at.attribute_name = 'tueste'; n = nodo(t, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 8; c = nodo(t, 'ShaderNodeTexCoord'); LK(c.outputs['Object'], n.inputs[0]); ad = nodo(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); LK(n.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .34; LK(at.outputs['Fac'], ad.inputs[2]); cr = nodo(t, 'ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .12, (.86, .68, .42, 1); e[1].position, e[1].color = .98, (.24, .075, .018, 1); e1 = e.new(.45); e1.color = (.72, .37, .11, 1); e1 = e.new(.72); e1.color = (.50, .19, .045, 1); LK(ad.outputs[0], cr.inputs[0]); LK(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .48; b.inputs['Subsurface Weight'].default_value = .08; b.inputs['Subsurface Radius'].default_value = (.01, .004, .002); bu = nodo(t, 'ShaderNodeBump'); bu.inputs['Distance'].default_value = .0016; bu.inputs['Strength'].default_value = .7; LK(n.outputs[0], bu.inputs['Height']); LK(bu.outputs[0], b.inputs['Normal'])
    o = malla(nombre, V, F, m); z = []
    for a in u:
        for q in th: g = np.exp(-(((q - np.pi / 2 + .22 * a) / .24) ** 2)) * max(1 - (abs(a) / .80) ** 4, 0); z.append(np.clip(.28 + .30 * max(np.sin(q), 0) + .22 * abs(a) ** 5 - .62 * g + r.normal(0, .01), 0, 1))
    a_ = o.data.attributes.new('tueste', 'FLOAT', 'POINT'); a_.data.foreach_set('value', np.array(z, np.float32)); return o
def azulejo(ph): return pbr('azulejo', f'{ph}/long_white_tiles', 1 / 1.1, (.83, .80, .72), rug=.75, bump=1.1)
def cocina(ph, horno=True):
    I = metal(); Ib = metal('inox_h', eje=0); oscuro = metal('hierro', (.05, .05, .05), .55, sucio=1); Z = azulejo(ph); piso = pbr('piso', f'{ph}/floor_tiles_06', .55, (.62, .52, .46), rug=.8); R = {}
    plano('suelo', (-2.3, -3, 0), (5, 0, 0), (0, 5, 0), piso); plano('pared_y', (-2.3, 2, 0), (5, 0, 0), (0, 0, 3), Z)
    # pared x con ventana (y -.35..0.75, z 1.35..2.3)
    for a, b, c in (((-2.3, -3, 0), (0, 5, 0), (0, 0, 1.38)), ((-2.3, -3, 2.3), (0, 5, 0), (0, 0, .7)), ((-2.3, -3, 1.38), (0, 2.5, 0), (0, 0, .92)), ((-2.3, .62, 1.38), (0, 1.38, 0), (0, 0, .92))): plano('pared_x', a, b, c, Z)
    gr = material('marco')[0]; gr.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .16, .15, 1)
    for c, t in (((-2.3, .06, 1.36), (.12, 1.2, .05)), ((-2.3, .06, 2.31), (.10, 1.2, .05)), ((-2.3, -.52, 1.84), (.10, .05, .95)), ((-2.3, .64, 1.84), (.10, .05, .95)), ((-2.3, .06, 1.84), (.05, .03, .95)), ((-2.3, .06, 1.84), (.05, 1.15, .03))): caja('marco', c, t, gr)
    plano('cielo', (-2.75, -2, .8), (0, 4, 0), (0, 0, 2.3), emite('cielo', (1., .50, .24), 2.6))
    # mesa y estufa contra la pared x; campana
    caja('mesa', (-1.95, .55, .88), (.68, 1.5, .04), Ib); caja('mesa_f', (-1.95, .55, .45), (.60, 1.4, .80), I)
    for o in trae(ph, 'pot_enamel_01', (-1.95, .30, .90), .24, 40) + trae(ph, 'brass_pot_01', (-1.85, .86, .90), .26, 10) + trae(ph, 'wooden_bowl_01', (-1.75, -.02, .90), .09) + trae(ph, 'yellow_onion', (-1.72, -.01, .935), .07): pass
    # pared y: repisa con trastes, mesa con tabla
    caja('mesa2', (-.6, 1.66, .88), (2.6, .66, .04), Ib); caja('mesa2_f', (-.6, 1.70, .45), (2.5, .58, .80), I)
    for z in (1.50, 1.90): caja('repisa', (-.6, 1.84, z), (2.5, .30, .025), Ib)
    for n, p, h, g in (('brass_pot_02', (-1.45, 1.82, 1.513), .20, 0), ('pot_enamel_01', (-1.05, 1.84, 1.513), .22, 70), ('long_life_food', (-.70, 1.82, 1.513), .17, 0), ('brass_pot_01', (-.25, 1.82, 1.513), .21, 120), ('wooden_bowl_01', (.12, 1.82, 1.513), .10, 0), ('plastic_crate_01', (-1.2, 1.84, 1.913), .22, 90), ('pot_enamel_01', (-.55, 1.84, 1.913), .24, 200), ('brass_pot_02', (-.1, 1.84, 1.913), .2, 30), ('yellow_onion', (-.95, 1.60, .90), .08, 0), ('yellow_onion', (-.86, 1.66, .90), .075, 80), ('food_lime_01', (-.72, 1.55, .90), .05, 0), ('wooden_bowl_01', (-.35, 1.62, .90), .11, 0)): trae(ph, n, p, h, g)
    for n, x, g in (('brass_pan_01', -1.2, 0), ('brass_pan_01', .3, 0)): trae(ph, n, (x, 1.62, .90), ancho=.42, giro=30)
    if horno:
        # horno de piso: caja con boca a la altura de la cintura
        y0, y1, x = -1.30, -.64, .46
        caja('h_base', (0, (y0 + y1) / 2, .47), (2 * x, y1 - y0, .94), I); caja('h_techo', (0, (y0 + y1) / 2, 1.30), (2 * x, y1 - y0, .10), Ib); [caja('h_lado', (s * (x - .04), (y0 + y1) / 2, 1.095), (.08, y1 - y0, .31), I) for s in (-1, 1)]; caja('h_fondo', (0, y0 + .03, 1.095), (.8, .06, .31), oscuro); caja('h_piso', (0, (y0 + y1) / 2 - .01, .945), (.76, y1 - y0 - .03, .012), oscuro); caja('h_puerta', (0, y1 + .010, .80), (.74, .035, .26), Ib); caja('h_jala', (0, y1 + .055, .87), (.5, .018, .018), oscuro); plano('resistencia', (-.36, y0 + .08, 1.245), (.72, 0, 0), (0, .5, 0), emite('resistencia', (1, .33, .08), 9))
        detalles_horno(y0, y1, x, oscuro)
    return R
def charola(ph, pan=True):
    """charola de lamina con papas asadas, limones y cebolla; padre vacio para animarla"""
    e = bpy.data.objects.new('charola', None); bpy.context.collection.objects.link(e); a, b, h = .235, .165, .032; m = metal('lamina', (.42, .41, .39), .36, eje=0, sucio=1); V, F = [], []; r = .035
    def anillo(x, y, rr, z): return [(sx * (x - rr) + rr * np.cos(t), sy * (y - rr) + rr * np.sin(t), z) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(t0, t0 + 90, 7))]
    Rr = [anillo(a - .02, b - .02, r - .01, .002), anillo(a - .008, b - .008, r, h * .6), anillo(a, b, r, h), anillo(a + .010, b + .010, r + .01, h + .003), anillo(a + .012, b + .012, r + .01, h - .003)]; n = 28
    for q in Rr: V += q
    F = [tuple(range(n))] + [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(Rr) - 1) for i in range(n)]; o = malla('lamina', V, F, m); x = o.modifiers.new('g', 'SOLIDIFY'); x.thickness = .0018; o.parent = e; g = np.random.default_rng(4); ob = [o]
    for i in range(12 if pan else 0):
        b = bolillo('bolillo', g); b.location = (-.165 + .11 * (i % 4) + g.normal(0, .004), -.100 + .098 * (i // 4) + g.normal(0, .004), .004); b.rotation_euler = (g.normal(0, .05), 0, np.pi / 2 + g.normal(0, .16)); b.scale = (.74, 1.28, 1.28); b.parent = e; ob.append(b)
    for i in range(0 if pan else 15): x, y = (-.17 + .085 * (i % 5) + g.normal(0, .008), -.095 + .095 * (i // 5) + g.normal(0, .008)); k = 'sweet_potato' if i not in (3, 8, 11) else ('food_lime_01' if i != 8 else 'yellow_onion'); ob += trae(ph, k, (x, y, .006), ancho=.098 if k == 'sweet_potato' else .055, acuesta=k == 'sweet_potato', giro=g.uniform(0, 360))
    bpy.context.view_layer.update()
    for q in list(bpy.data.objects):
        if q.type == 'EMPTY' and '_e' in q.name and q.parent is None and abs(q.matrix_world.translation[0]) < .3 and q.matrix_world.translation[2] < .1: q.parent = e
    # dos trapos doblados para agarrarla
    t = pbr('trapo', f'{ph}/gingham_check', 7, (.95, .9, .85)); tp = []
    for s in (-1, 1):
        u = np.linspace(0, 1, 15); w = np.linspace(-.062, .062, 9); pf = np.array([(a - .040, h + .006), (a - .012, h + .012), (a + .008, h + .013), (a + .018, h + .006), (a + .018, h - .012), (a + .010, h - .030), (a - .012, h - .036), (a - .045, h - .038)]); pp = np.stack([np.interp(u, np.linspace(0, 1, 8), pf[:, c]) for c in (0, 1)], 1); VV = [(s * p[0], .055 + q + .004 * np.sin(9 * uu + s), p[1] + .0025 * np.sin(60 * q + 5 * uu)) for p, uu in zip(pp, u) for q in w]; FF = [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(14) for j in range(8)]; c = malla('trapo', VV, FF, t, [(uu * .16, q) for uu in u for q in w]); z = c.modifiers.new('g', 'SOLIDIFY'); z.thickness = .006; z.offset = 1 if s > 0 else -1; z = c.modifiers.new('s', 'SUBSURF'); c.parent = e; tp.append(c)
    return e, ob + tp
