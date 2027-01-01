"""La cocinera: cabeza 11 con edad + filipina de la chef + paliacate + pelo de hebras + mandil listo para simular."""
from persona import *
import bmesh
from mathutils.bvhtree import BVHTree
def pbr(nombre, d, esc=1., tono=None, rug=1., bump=1., metal=0., coord='UV', satu=1., mezcla=None):
    """material con color, rugosidad y normal de Poly Haven"""
    m, t, b = material(nombre); L = t.links.new; tc = nodo(t, 'ShaderNodeTexCoord'); mp = nodo(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (esc,) * 3 if np.isscalar(esc) else (*esc, 1); L(tc.outputs[coord], mp.inputs[0]); T = {k: nodo(t, 'ShaderNodeTexImage', image=img(f'{d}/{k}.jpg', k == 'color')) for k in ('color', 'rugosidad', 'normal')}
    for x in T.values():
        L(mp.outputs[0], x.inputs[0])
        if coord != 'UV': x.projection = 'BOX'; x.projection_blend = .15
    hs = nodo(t, 'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = satu; L(T['color'].outputs[0], hs.inputs['Color']); mu = nodo(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (*(tono or (1, 1, 1)), 1); L(hs.outputs[0], mu.inputs[6]); L(mu.outputs[2], b.inputs['Base Color'])
    r = nodo(t, 'ShaderNodeMath', operation='MULTIPLY'); r.inputs[1].default_value = rug; L(T['rugosidad'].outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Roughness']); n = nodo(t, 'ShaderNodeNormalMap'); n.inputs[0].default_value = bump; L(T['normal'].outputs[0], n.inputs[1]); L(n.outputs[0], b.inputs['Normal']); b.inputs['Metallic'].default_value = metal; return m
def ropa(d, pre, ph, tela=(.80, .79, .74), manos=(1, 1, 1)):
    """textura del cuerpo: donde hay piel, piel; lo demas, algodon tejido"""
    m = piel('ropa', d, pre, tono=manos); t = m.node_tree; b = t.nodes['Principled BSDF']; L = t.links.new; c = next(n for n in t.nodes if n.type == 'TEX_IMAGE' and 'color' in n.image.filepath); sp = nodo(t, 'ShaderNodeSeparateColor'); L(c.outputs[0], sp.inputs[0]); q = nodo(t, 'ShaderNodeMath', operation='SUBTRACT'); L(sp.outputs[0], q.inputs[0]); L(sp.outputs[2], q.inputs[1]); mk = nodo(t, 'ShaderNodeMapRange'); mk.inputs[1].default_value = .05; mk.inputs[2].default_value = .11; L(q.outputs[0], mk.inputs[0])
    tc = nodo(t, 'ShaderNodeTexCoord'); mp = nodo(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14,) * 3; L(tc.outputs['UV'], mp.inputs[0]); nn = nodo(t, 'ShaderNodeTexImage', image=img(f'{ph}/rough_linen/normal.jpg', False)); L(mp.outputs[0], nn.inputs[0]); nm = nodo(t, 'ShaderNodeNormalMap'); nm.inputs[0].default_value = .5; L(nn.outputs[0], nm.inputs[1])
    b2 = nodo(t, 'ShaderNodeBsdfPrincipled'); mu = nodo(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (*tela, 1); L(c.outputs[0], mu.inputs[6]); ma = nodo(t, 'ShaderNodeTexNoise'); ma.inputs['Scale'].default_value = 7; ma.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], ma.inputs[0]); mr = nodo(t, 'ShaderNodeMapRange'); mr.inputs[1].default_value = .52; mr.inputs[2].default_value = .75; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = .35; L(ma.outputs[0], mr.inputs[0])
    su = nodo(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); L(mr.outputs[0], su.inputs[0]); L(mu.outputs[2], su.inputs[6]); su.inputs[7].default_value = (.62, .50, .36, 1); L(su.outputs[2], b2.inputs['Base Color']); b2.inputs['Roughness'].default_value = .88; b2.inputs['Sheen Weight'].default_value = .25
    nb = next(n for n in t.nodes if n.type == 'NORMAL_MAP' and n != nm); vm = nodo(t, 'ShaderNodeVectorMath', operation='ADD'); L(nm.outputs[0], vm.inputs[0]); L(nb.outputs[0], vm.inputs[1]); vn = nodo(t, 'ShaderNodeVectorMath', operation='NORMALIZE'); L(vm.outputs[0], vn.inputs[0]); L(vn.outputs[0], b2.inputs['Normal'])
    mx = nodo(t, 'ShaderNodeMixShader'); L(mk.outputs[0], mx.inputs[0]); L(b2.outputs[0], mx.inputs[1]); L(b.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.nodes['Material Output'].inputs['Surface']); return m
def reposo(o):
    """las coordenadas 'Object' de las texturas se congelan en la pose de reposo; si no, poros y lunares nadan sobre la malla al moverse"""
    me = o.data; a = me.attributes.new('rp', 'FLOAT_VECTOR', 'POINT'); c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); a.data.foreach_set('vector', c)
    for m in me.materials:
        if not m or m.get('rp'): continue
        m['rp'] = 1; t = m.node_tree; n = nodo(t, 'ShaderNodeAttribute'); n.attribute_name = 'rp'
        for l in [l for l in t.links if l.from_node.type == 'TEX_COORD' and l.from_socket.name == 'Object']: t.links.new(n.outputs['Vector'], l.to_socket)
def coords(M): a = np.empty(len(M.data.vertices) * 3); M.data.vertices.foreach_get('co', a); W = np.array(M.matrix_world); return a.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
def malla(nombre, V, F, mat=None, uv=None, liso=True):
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); o = bpy.data.objects.new(nombre, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if uv is not None: l = me.uv_layers.new(name='UVMap'); ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); l.data.foreach_set('uv', np.asarray(uv)[ix].ravel())
    if liso:
        for p in me.polygons: p.use_smooth = True
    return o
def hereda(o, M, Vm, A, k=4):
    """pesos del esqueleto copiados del cuerpo mas cercano"""
    from scipy.spatial import cKDTree
    G = [g.name for g in M.vertex_groups]; W = np.zeros((len(M.data.vertices), len(G)))
    for v in M.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    V = coords(o); d, i = cKDTree(Vm).query(V, k=k); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); P = (W[i] * w[..., None]).sum(1); P[P < .02] = 0; P /= P.sum(1, keepdims=True)
    for j, n in enumerate(G):
        q = np.nonzero(P[:, j])[0]
        if len(q):
            g = o.vertex_groups.new(name=n)
            for v in q: g.add([int(v)], float(P[v, j]), 'REPLACE')
    m = o.modifiers.new('arm', 'ARMATURE'); m.object = A; return P
def cocinera(rb, tx, ph, pelo=True, sub=2, mandil=(.42, .47, .55)):
    """regresa dict con A (armadura), cabeza, cuerpo, mandil, tiras, paliacate"""
    A, H = carga('Female_Adult_11', rb, sub=sub); A2, B = carga('Chef_Female_01', rb, facial=False, sub=min(sub, 1), suf='_a'); bpy.context.view_layer.update()
    # cabeza: quita el cuerpo con sueter; cuerpo: quita la cabeza de la chef
    for o, malo in ((H, 'body'), (B, 'head')):
        k = [i for i, m in enumerate(o.data.materials) if malo in m.name][0]; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == k], context='FACES'); 
        if o is B:  # fuera el mandil blanco y la cinta que trae puestos la chef
            W_ = np.array(o.matrix_world); wz = lambda c: (W_ @ np.array([*c, 1]))[:3]
            fa = [f for f in bm.faces if (lambda q: q[2] < .96 and abs(q[0]) < .36 and q[2] > .30)(wz(f.calc_center_median()))]; uvl = bm.loops.layers.uv.active; im = img(f'{rb}/Chef_Female_01/f110_body_color.tga'); w_, h_ = im.size; px = np.empty(w_ * h_ * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h_, w_, 4)
            bl = []
            for f in fa:
                u_ = np.mean([l[uvl].uv[:] for l in f.loops], 0)
                if px[int(u_[1] % 1 * (h_ - 1)), int(u_[0] % 1 * (w_ - 1)), :3].min() > .35: bl.append(f)
            Wi = np.linalg.inv(W_); pc = (Wi @ np.array([0, 0, .79, 1]))[:3]; e_ = list({x for f in bl for x in f.edges}); v_ = list({x for f in bl for x in f.verts}); r_ = bmesh.ops.bisect_plane(bm, geom=v_ + e_ + bl, plane_co=pc, plane_no=(0, 0, 1)); nv_ = {v for f in bl if f.is_valid for v in f.verts} | {g for g in r_['geom'] if isinstance(g, bmesh.types.BMVert)}
            q = [f for f in bm.faces if all(v in nv_ for v in f.verts) and wz(f.calc_center_median())[2] < .789 and abs(wz(f.calc_center_median())[0]) < .36 and wz(f.calc_center_median())[2] > .3]
            q = [f for f in q if px[int(np.mean([l[uvl].uv.y for l in f.loops]) % 1 * (h_ - 1)), int(np.mean([l[uvl].uv.x for l in f.loops]) % 1 * (w_ - 1)), :3].min() > .35]
            bmesh.ops.delete(bm, geom=q, context='FACES')
        bm.to_mesh(o.data); bm.free()
    B.parent = A; B.matrix_parent_inverse = H.matrix_parent_inverse.copy(); [setattr(m, 'object', A) for m in B.modifiers if m.type == 'ARMATURE']; bpy.data.objects.remove(A2); bpy.context.view_layer.update()
    d11, dch = f'{rb}/Female_Adult_11', f'{rb}/Chef_Female_01'; hm = next(m for m in H.data.materials if 'head' in m.name); t = hm.node_tree; next(n for n in t.nodes if n.type == 'TEX_IMAGE' and 'color' in n.image.filepath).image = img(f'{tx}/cara_color.png'); al = nodo(t, 'ShaderNodeTexImage', image=img(f'{tx}/cara_altura.png', False)); bu = nodo(t, 'ShaderNodeBump'); bu.inputs['Distance'].default_value = .0055; bu.inputs['Strength'].default_value = .8; pr = t.nodes['Principled BSDF']; v = pr.inputs['Normal'].links[0].from_socket; t.links.new(al.outputs[0], bu.inputs['Height']); t.links.new(v, bu.inputs['Normal']); t.links.new(bu.outputs[0], pr.inputs['Normal'])
    for i, m in enumerate(B.data.materials):
        if 'body' in m.name: B.data.materials[i] = ropa(dch, 'f110_body', ph, manos=(.97, .90, .84))
    Vh, Vb = coords(H), coords(B); R = dict(A=A, cabeza=H, cuerpo=B)
    # paliacate: copia del casco del pelo, despegada 7 mm
    hi = next(i for i, m in enumerate(H.data.materials) if 'head' in m.name); Nn = np.empty(len(Vh) * 3); H.data.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3); W3 = np.array(H.matrix_world)[:3, :3]; Nn = Nn @ W3.T; Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9
    lim = lambda q: 1.694 - (q[:, 1] + .035) * .74  # plano: alto al frente, bajo en la nuca
    bm = bmesh.new(); bm.from_mesh(H.data); bm.transform(H.matrix_world); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != hi], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -.035, 1.694), plane_no=(0, .74, 1), clear_inner=True)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > .128], context='FACES'); base = BVHTree.FromBMesh(bm)
    bm.normal_update(); bm.verts.ensure_lookup_table(); bb_ = [v for v in bm.verts if v.is_boundary]
    for _ in range(5): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True, smooth=.6); bm.normal_update()
    for v in bm.verts:  # despegado del pelo, con pliegues que corren hacia el nudo de la nuca y orilla doblada
        lo = base.find_nearest(v.co); x, y, zz = v.co; f = np.arctan2(x, zz - 1.585); dn = np.sqrt(x * x + (y - .125) ** 2 + (zz - 1.585) ** 2); pl = sum(a_ * abs(np.sin(w_ * f + ph_ + 1.3 * np.sin(9 * y + ph_))) ** 1.6 for a_, w_, ph_ in ((.0040, 5.3, .4), (.0026, 9.1, 1.9), (.0016, 17., .8))) * (.35 + 1.1 * np.exp(-(dn / .10) ** 2)); al = zz + .74 * (y + .035) - 1.694; ori = np.exp(-((al - .006) / .0045) ** 2); e = .0042 + pl + .0016 * ori; v.co = lo[0] + lo[1] * max(min((v.co - lo[0]).dot(lo[1]), .004) + e, e)
    pv = [v.co[:] for v in bm.verts]; pf = [[v.index for v in f.verts] for f in bm.faces]; bm.verts.index_update(); pf = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    rojo, tt, bb = material('paliacate'); cc = nodo(tt, 'ShaderNodeTexCoord'); vo = nodo(tt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 48; vo.inputs['Randomness'].default_value = .12; tt.links.new(cc.outputs['Object'], vo.inputs['Vector']); cr = nodo(tt, 'ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .15, (.62, .58, .52, 1); e[1].position, e[1].color = .20, (.11, .010, .014, 1); tt.links.new(vo.outputs[0], cr.inputs[0]); tt.links.new(cr.outputs[0], bb.inputs['Base Color']); bb.inputs['Roughness'].default_value = .85; bb.inputs['Sheen Weight'].default_value = .4
    wv = nodo(tt, 'ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 22; wv.inputs['Detail'].default_value = 3; tt.links.new(cc.outputs['Object'], wv.inputs[0]); b_ = nodo(tt, 'ShaderNodeBump'); b_.inputs['Distance'].default_value = .012; b_.inputs['Strength'].default_value = .6; tt.links.new(wv.outputs[0], b_.inputs['Height']); tt.links.new(b_.outputs[0], bb.inputs['Normal'])
    pa = malla('paliacate', pv, pf, rojo); hereda(pa, H, Vh, A, 2); s = pa.modifiers.new('g', 'SOLIDIFY'); s.thickness = .0016; s.offset = 1; s = pa.modifiers.new('s', 'SUBSURF'); s.levels = 0; s.render_levels = 1; R['paliacate'] = pa; nudo(R, rojo, H, Vh, A)
    if pelo: R['pelo'] = hebras(A, H, Vh, Nn, hi, lim); R['chongo'] = chongo(A, Vh, R['pelo'].data.materials[0])
    R.update(delantal(A, B, Vb, ph, mandil)); [reposo(o) for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]; return R
def hebras(A, H, Vh, Nn, hi, lim, n=5200):
    """pelo de verdad entre la frente y el paliacate, y mechones sueltos; va pegado al hueso de la cabeza"""
    r = np.random.default_rng(5); im = img(bpy.path.abspath(next(n_ for n_ in H.data.materials[hi].node_tree.nodes if n_.type == 'TEX_IMAGE' and 'cara_color' in n_.image.filepath).image.filepath)); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)[..., :3].max(2); uv = H.data.uv_layers.active.data; T = []
    for p in H.data.polygons:
        if p.material_index != hi: continue
        v = list(p.vertices); l = list(p.loop_indices)
        for a in range(1, len(v) - 1): T.append(([v[0], v[a], v[a + 1]], [uv[l[0]].uv[:], uv[l[a]].uv[:], uv[l[a + 1]].uv[:]]))
    I = np.array([t[0] for t in T]); U = np.array([t[1] for t in T]); ar = np.linalg.norm(np.cross(Vh[I[:, 1]] - Vh[I[:, 0]], Vh[I[:, 2]] - Vh[I[:, 0]]), axis=1); ar[(Vh[I].mean(1)[:, 2] < 1.55)] = 0; k = r.choice(len(I), n * 14, p=ar / ar.sum()); b = r.dirichlet((1, 1, 1), len(k)); P = (Vh[I[k]] * b[..., None]).sum(1); N = (Nn[I[k]] * b[..., None]).sum(1); q = (U[k] * b[..., None]).sum(1); osc = px[(np.clip(q[:, 1], 0, .999) * h).astype(int), (np.clip(q[:, 0], 0, .999) * w).astype(int)]
    ok = (osc < .30) & (P[:, 2] > lim(P) - np.where(P[:, 1] > .05, .085, .055)) & (P[:, 2] < lim(P) + .01) & (P[:, 1] > -.06); P, N = P[ok][:n], N[ok][:n]; arb = BVHTree.FromPolygons([tuple(v) for v in Vh], I.tolist()); C = []
    for p, m in zip(P, N):
        m = m / np.linalg.norm(m); s = r.random() < .018; d = np.array([-.25 * np.sign(p[0]) * (abs(p[0]) > .03), .95, .45 if p[1] < .02 else -.25]); d -= m * (d @ m); d /= np.linalg.norm(d); d += r.normal(0, .10, 3); L = r.uniform(.035, .075) if not s else r.uniform(.04, .09); c = [p - m * .001]
        for j in range(1, 9):
            x = c[-1] + d * L / 8
            if s: d = d * .8 + np.array([np.sign(p[0]) * .15, -.35, -.5]) * .28 + r.normal(0, .08, 3); x = x + m * .0022
            else: lo = arb.find_nearest(x); x = np.array(lo[0]) + np.array(lo[1]) * (.0008 + .0022 * np.sin(np.pi * j / 9) * r.uniform(.4, 1.3))
            c.append(x)
        C.append(c)
    C = np.array(C); cu = bpy.data.hair_curves.new('pelo'); cu.add_curves([9] * len(C)); cu.points.foreach_set('position', C.reshape(-1).astype(np.float32)); rd = np.tile(np.linspace(.000045, .00002, 9), len(C)).astype(np.float32); at = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); at.data.foreach_set('value', rd); o = bpy.data.objects.new('pelo', cu); bpy.context.collection.objects.link(o)
    m = bpy.data.materials.new('pelo'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); hb = nodo(t, 'ShaderNodeBsdfHairPrincipled'); hb.parametrization = 'MELANIN'; hb.inputs['Melanin'].default_value = .93; hb.inputs['Melanin Redness'].default_value = .35; hb.inputs['Roughness'].default_value = .32; hb.inputs['Random Color'].default_value = .25; ou = nodo(t, 'ShaderNodeOutputMaterial'); t.links.new(hb.outputs[0], ou.inputs[0]); cu.materials.append(m)
    pb = A.data.bones['Bip01 Head']; o.parent = A; o.parent_type = 'BONE'; o.parent_bone = pb.name; o.matrix_parent_inverse = (A.matrix_world @ pb.matrix_local @ Matrix.Translation((0, pb.length, 0))).inverted(); return o
def chongo(A, Vh, mat, n=3400):
    """hebras enrolladas sobre el chongo, para que de cerca no se vea hecho de laminas"""
    q = Vh[(Vh[:, 1] > .150) & (Vh[:, 2] > 1.55)]; c = (q.min(0) + q.max(0)) / 2; c[0] = 0; ra = (q.max(0) - q.min(0)) / 2; c[1] -= .012; ra = ra * .93; r = np.random.default_rng(9); C = []
    for i in range(n):
        ax = np.array([r.normal(0, .55), 1, r.normal(0, .55)]); ax /= np.linalg.norm(ax); u = np.cross(ax, [0, 0, 1]); u /= np.linalg.norm(u); w = np.cross(ax, u); h = r.uniform(-.92, .95); rr = np.sqrt(1 - h * h); a0 = r.uniform(0, 6.28); L = r.uniform(1.0, 2.6); s = r.random() < .05; fq, am, f2 = r.uniform(6, 14), r.uniform(.006, .028), r.uniform(0, 6); z = []
        for j in range(14):
            a = a0 + L * j / 13; d = ax * (h + am * 1.5 * np.sin(fq * a + f2)) + rr * (u * np.cos(a) + w * np.sin(a)); k = r.uniform(.985, 1.005) * (1 + am * np.cos(fq * a)) + (.012 + .10 * (j / 13) ** 2 * r.uniform(.3, 1)) * s; z.append(c + d * ra * k)
        C.append(z)
    C = np.array(C); cu = bpy.data.hair_curves.new('chongo'); cu.add_curves([14] * n); cu.points.foreach_set('position', C.reshape(-1).astype(np.float32)); at = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.tile(np.linspace(.00013, .00005, 14), n).astype(np.float32)); o = bpy.data.objects.new('pelo_chongo', cu); bpy.context.collection.objects.link(o); mat = mat.copy(); h_ = next(x for x in mat.node_tree.nodes if x.type == 'BSDF_HAIR_PRINCIPLED'); h_.inputs['Melanin'].default_value = .985; h_.inputs['Melanin Redness'].default_value = .08; h_.inputs['Roughness'].default_value = .42; cu.materials.append(mat); pb = A.data.bones['Bip01 Head']; o.parent = A; o.parent_type = 'BONE'; o.parent_bone = pb.name; o.matrix_parent_inverse = (A.matrix_world @ pb.matrix_local @ Matrix.Translation((0, pb.length, 0))).inverted(); print('chongo', c.round(3), ra.round(3)); return o
def delantal(A, B, Vb, ph, tono):
    """mandil de peto en pose de reposo: malla regular sobre el cuerpo; 'pin' = cuello y cintura"""
    arb = BVHTree.FromPolygons([tuple(v) for v in Vb], [list(p.vertices) for p in B.data.polygons]); nu, nv = 53, 84; z = np.linspace(1.315, .50, nv); V = np.zeros((nv, nu, 3)); zc = 1.035; eje = np.array([0, .03])
    ang = np.where(z > 1.10, np.radians(40) + (1.315 - z) / .215 * np.radians(24), np.radians(64) + np.clip((1.10 - z) / .08, 0, 1) * np.radians(46)); rmax = np.zeros(nu)
    for i in range(nv):
        for j in range(nu):
            a = -np.pi / 2 + ang[i] * (2 * j / (nu - 1) - 1); d = np.array([np.cos(a), np.sin(a), 0]); hit = arb.ray_cast(Vector((eje[0] + d[0] * .42, eje[1] + d[1] * .42, z[i])), Vector((-d[0], -d[1], 0))); rr = .42 - hit[3] if hit[0] else .10
            rr = min(rr, .235)
            if z[i] < .98: rmax[j] = max(rmax[j], rr); rr = rmax[j] + (.98 - z[i]) * .05
            V[i, j] = [eje[0] + d[0] * (rr + .010), eje[1] + d[1] * (rr + .010), z[i]]
    from scipy.ndimage import gaussian_filter
    for c in range(2): V[..., c] = gaussian_filter(V[..., c], (2.2, 1.2), mode='nearest')
    F = [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu - 1)]; du = np.concatenate([np.zeros((nv, 1)), np.cumsum(np.linalg.norm(np.diff(V, axis=1), axis=2), 1)], 1); du -= du[:, nu // 2:nu // 2 + 1]; uv = np.stack([du, np.repeat(z[:, None], nu, 1)], -1).reshape(-1, 2)
    mt = pbr('mezclilla', f'{ph}/denim_fabric_04', 3.2, tono, bump=1.3); o = malla('mandil', V.reshape(-1, 3), F, mt, uv); hereda(o, B, Vb, A); ci = int(np.argmin(abs(z - zc))); g = o.vertex_groups.new(name='pin')
    for i in range(nv):
        for j in range(nu):
            e = min(j, nu - 1 - j); p = 1. if (i < 2 and e < 7) or abs(i - ci) <= 1 else (.35 if i < 2 else 0)
            if p: g.add([i * nu + j], p, 'REPLACE')
    o.shape_key_add(name='Basis'); k = o.shape_key_add(name='flojo'); q = V.copy()
    for i in range(nv): w = np.clip((1.24 - z[i]) / .20, 0, 1); q[i, :, 1] -= .055 * w; q[i, :, 0] *= 1 + .05 * w
    k.data.foreach_set('co', q.reshape(-1)); R = dict(mandil=o)
    # tiras: cuello (de esquina a esquina por atras) y cintura (de los lados a la espalda)
    def cinta(n_, P, an, N, pin=True):
        P = np.array(P, float); s = np.linspace(0, 1, len(P)); t = np.linspace(0, 1, 44); from_ = np.stack([np.interp(t, s, P[:, c]) for c in range(3)], 1); from_[1:-1] = gaussian_filter(from_, (1.6, 0), mode='nearest')[1:-1]; 
        T = np.gradient(from_, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W_ = np.cross(N(from_), T); W_ /= np.linalg.norm(W_, axis=1, keepdims=True); v = np.stack([from_ - W_ * an / 2, from_ + W_ * an / 2], 1).reshape(-1, 3); f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(t) - 1)]; c = malla(n_, v, f, mt, np.stack([np.tile([0, an], len(t)), np.repeat(t * np.linalg.norm(np.diff(from_, axis=0), axis=1).sum(), 2)], 1), False); hereda(c, B, Vb, A); x = c.modifiers.new('g', 'SOLIDIFY'); x.thickness = .0022; return c
    fuera = lambda p: p - np.stack([p[:, 0] * 0, p[:, 0] * 0 + .05, p[:, 2]], 1)
    def pega(x, y, zz, e=.006): h = arb.find_nearest(Vector((x, y, zz))); return np.array(h[0]) + np.array(h[1]) * e
    c0, c1 = V[0, 1], V[0, -2]; L = [c0] + [pega(*p) for p in ((-.105, -.06, 1.375), (-.095, .01, 1.435), (-.07, .09, 1.455), (0, .14, 1.45), (.07, .09, 1.455), (.095, .01, 1.435), (.105, -.06, 1.375))] + [c1]; R['cuello'] = cinta('cuello', L, .024, fuera)
    a0, a1 = V[ci, 0], V[ci, -1]; aa = np.arctan2(a1[1] - .03, a1[0]); esp = []
    for a in np.linspace(aa, np.pi - aa, 11)[1:-1]: h = arb.ray_cast(Vector((np.cos(a) * .42, .03 + np.sin(a) * .42, zc)), Vector((-np.cos(a), -np.sin(a), 0))); esp.append(np.array(h[0]) + np.array([np.cos(a), np.sin(a), 0]) * .008)
    R['cintura'] = cinta('cintura', [a1] + esp + [a0], .03, lambda p: p - np.stack([p[:, 0] * 0, p[:, 0] * 0 + .03, p[:, 2]], 1)); return R

def maniqui(A, B, Vb):
    """cuerpo liso y cerrado alrededor del real: es el que choca con la tela (la ropa de verdad tiene dobleces que la enredan)"""
    from scipy.ndimage import gaussian_filter
    arb = BVHTree.FromPolygons([tuple(v) for v in Vb], [list(p.vertices) for p in B.data.polygons]); z = np.linspace(1.42, .40, 60); nu = 72; R = np.zeros((60, nu)); an = np.linspace(0, 2 * np.pi, nu, endpoint=False); ce = np.array([0, .03])
    for i, h in enumerate(z):
        for j, a in enumerate(an):
            d = np.array([np.cos(a), np.sin(a), 0]); q = arb.ray_cast(Vector((d[0] * .42, ce[1] + d[1] * .42, h)), Vector((-d[0], -d[1], 0))); R[i, j] = min(.42 - q[3], .185 if h > 1.05 else .21) if q[0] else .12
    R = np.maximum(gaussian_filter(R, (1.5, 1.5), mode=('nearest', 'wrap')), gaussian_filter(R, (.6, .6), mode=('nearest', 'wrap'))); R[z < .9] = np.maximum(R[z < .9], R[np.argmin(abs(z - .9))] * .9); V = [(R[i, j] * np.cos(a), ce[1] + R[i, j] * np.sin(a), h) for i, h in enumerate(z) for j, a in enumerate(an)]; F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j)[::-1] for i in range(59) for j in range(nu)]; o = malla('maniqui', V, F); hereda(o, B, Vb, A, 8); return o

def nudo(R, mat, H, Vh, A):
    """nudo del paliacate en la nuca con dos puntas"""
    c = np.array([0, .128, 1.572]); th = np.linspace(0, 2 * np.pi, 24, endpoint=False); ph = np.linspace(.05, np.pi - .05, 14); V = [c + np.array([.021 * np.sin(p) * np.cos(t), .012 * np.sin(p) * np.sin(t) , .014 * np.cos(p)]) * (1 + .16 * np.sin(3 * t + 4 * p)) for p in ph for t in th]; F = [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(13) for j in range(24)]; P = [malla('paliacate_n', V, F, mat)]
    for s_ in (-1, 1):
        u = np.linspace(0, 1, 16); w = np.linspace(-1, 1, 7); V = [c + np.array([s_ * (.008 + .052 * a + .012 * b * (1 - .7 * a)), .004 + .016 * np.sin(2.5 * a) + .006 * np.cos(4 * b + 3 * a), -.004 - .075 * a ** 1.3 + b * (.010 + .012 * np.sin(np.pi * min(a * 1.2, 1)))]) for a in u for b in w]; F = [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(15) for j in range(6)]; o = malla('paliacate_p', V, F, mat); z = o.modifiers.new('g', 'SOLIDIFY'); z.thickness = .0012; P.append(o)
    for o in P: hereda(o, H, Vh, A, 2)
