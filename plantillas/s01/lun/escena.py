"""Panaderia: muro de azulejo, dos barras con ocho ganchos, cinco mandiles y la mesa. Todo modelado aqui.
python escena.py <texturas> <salida> <toma> [clave=valor ...]
 tomas: ver CAM. claves: n (muestras), esc (%), luz=sol|sombra, letras=0|1, seq=<nombre de secuencia>, desde, hasta, caja=x0,y0,x1,y1 (px de 1080x1920)"""
import bpy, sys, math, json, random, pathlib, numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as w2c
AQ = pathlib.Path(__file__).resolve().parent; TX, SAL, TOMA = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]; K = dict(a.split('=', 1) for a in sys.argv[4:]); SAL.mkdir(parents=True, exist_ok=True)
random.seed(4); rg = np.random.default_rng(4); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection
SLOT = [-.75, -.25, .25, .75]; B1, B2 = 2.60, 1.70  # altura de las barras
PUESTOS = [(0, 0), (1, 0), (3, 0), (0, 1), (2, 1)]  # columna, barra de cada mandil; vacios: (2,0) (1,1) (3,1)
def mat(n, c, r=.5, m=0, em=0, coat=0, grano=0, gf=.15, img=None, sss=0, trans=0):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*c, 1); I['Roughness'].default_value = r; I['Metallic'].default_value = m; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .08
    if em: I['Emission Color'].default_value = (*c, 1); I['Emission Strength'].default_value = em
    if grano: tc = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = grano; no.inputs['Detail'].default_value = 5; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = gf; bu.inputs['Distance'].default_value = .004; t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], I['Normal'])
    if img: ti = t.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(img)); t.links.new(ti.outputs[0], I['Base Color']); M['ti'] = 1
    if img and em: t.links.new(ti.outputs[0], I['Emission Color'])
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.02, .012, .006)
    return M
def suave(o, a=.6):
    for f in o.data.polygons: f.use_smooth = True
    bpy.context.view_layer.objects.active = o
def malla(n, P, F, M, par=None, uv=None, liso=True):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); o = bpy.data.objects.new(n, me); COL.objects.link(o); me.materials.append(M)
    if uv is not None:
        l = me.uv_layers.new(); ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); l.data.foreach_set('uv', np.asarray(uv)[ix].ravel())
    if liso: [setattr(f, 'use_smooth', True) for f in me.polygons]
    if par: o.parent = par
    return o
def caja(n, d, p, M, bev=.006, rot=(0, 0, 0), par=None, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; o.scale = d; bpy.ops.object.transform_apply(scale=True); o.location = p; o.rotation_euler = rot; o.data.materials.append(M)
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = min(bev, min(d) * .49); x.segments = seg; x.limit_method = 'NONE'; suave(o)
    if par: o.parent = par
    return o
def cil(n, r, h, p, M, rot=(0, 0, 0), par=None, bev=.002, v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v); o = bpy.context.object; o.name = n; o.location = p; o.rotation_euler = rot; o.data.materials.append(M)
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 3
    bpy.ops.object.shade_auto_smooth(angle=.7)
    if par: o.parent = par
    return o
def torno(n, perf, M, par=None, k=56, p=(0, 0, 0)):
    P = [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), z) for r, z in perf for i in range(k)]; o = malla(n, P, [(a * k + i, a * k + (i + 1) % k, (a + 1) * k + (i + 1) % k, (a + 1) * k + i) for a in range(len(perf) - 1) for i in range(k)], M, par); o.location = p; return o
def curva(n, pts, r, M, par=None, plano=None, tipo='NURBS'):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_resolution = 4; c.resolution_u = 16; s = c.splines.new(tipo); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    if tipo == 'NURBS': s.order_u = 4; s.use_endpoint_u = True
    if plano: c.extrude = plano; c.bevel_depth = r
    else: c.bevel_depth = r
    s.use_smooth = True; o = bpy.data.objects.new(n, c); COL.objects.link(o); c.materials.append(M)
    if par: o.parent = par
    return o
def vacio(p=(0, 0, 0), rot=(0, 0, 0), par=None): o = bpy.data.objects.new('v', None); COL.objects.link(o); o.location = p; o.rotation_euler = rot; o.parent = par; return o
# --- azulejo: piezas hechas a mano, ninguna igual
TA = .1515; esm = mat('azulejo', (.10, .47, .46), .16, coat=.5, grano=9, gf=.10); t = esm.node_tree; at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'; t.links.new(at.outputs['Color'], t.nodes['Principled BSDF'].inputs['Base Color'])
P, F, C = [], [], []; nx = 13; LA = (-1, -.90, 0, .90, 1); h = TA / 2 - .0017
for i in range(-nx, nx + 1):
    for j in range(-6, 27):
        x, z = i * TA, .92 + (j + .5) * TA; a, b = rg.normal(0, .007, 2); d0 = rg.normal(0, .0007); k = len(P); m = 5; r0 = .010
        for q in range(m):
            for p in range(m): u, w = LA[p], LA[q]; e = max(abs(u), abs(w)); P.append((x + u * h, -.006 - d0 + (0.005 if e == 1 else 0) + a * u * h + b * w * h, z + w * h))
        F += [(k + q * m + p, k + q * m + p + 1, k + (q + 1) * m + p + 1, k + (q + 1) * m + p) for q in range(m - 1) for p in range(m - 1)]; v_ = rg.normal(0, .10); c = np.array((.035, .335, .315)) * (1 + v_ * 1.4) + np.array((.02, .0, .01)) * rg.normal(); C += [(*np.clip(c, 0, 1), 1)] * (m * m)
az = malla('muro', P, F, esm); ca = az.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array(C, np.float32).ravel()); x = az.modifiers.new('b', 'SUBSURF'); x.levels = x.render_levels = 1
caja('junta', (5, .05, 6), (0, .024, 2), mat('junta', (.50, .58, .55), .9, grano=60), 0)
# --- barras y ganchos en S
ace = mat('acero', (.62, .62, .60), .24, 1, grano=30, gf=.03); ace2 = mat('esmalteblanco', (.96, .95, .90), .22, coat=.8)
for z in (B1, B2):
    cil('barra', .0125, 2.6, (0, -.085, z), ace, (0, math.pi / 2, 0))
    for x in (-1.0, 0, 1.0): cil('sop', .008, .08, (x, -.045, z), ace, (math.pi / 2, 0, 0)); cil('sop2', .026, .008, (x, -.010, z), ace, (math.pi / 2, 0, 0))
def gancho(c, b):
    g = vacio((SLOT[c], -.085, (B1, B2)[b])); r, R = .021, .026; H = .080
    pts = [(0, r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.radians(200), math.radians(-20), 12)]; pts = [(0, -y, z) for _, y, z in pts]
    ab = [(0, -.0 - R * math.cos(a) * -1 * 1, -H + R * math.sin(a)) for a in np.linspace(math.radians(0), math.radians(-205), 12)]
    GE = 1.4; q = curva('s', [tuple(np.array(p_) * GE) for p_ in [(0, .021 * math.cos(a), .021 * math.sin(a)) for a in np.linspace(math.radians(215), math.radians(0), 10)] + [(0, .012, -.028), (0, -.010, -.050)] + [(0, -.004 - .026 * math.cos(a), -H + .026 * math.sin(a)) for a in np.linspace(math.radians(-20), math.radians(-200), 10)]], .0058, ace2, g); return g
G = {(c, b): gancho(c, b) for b in (0, 1) for c in range(4)}; COLG = -.106 * 1.4  # altura donde descansa la cinta, bajo la barra
# --- mandiles
D = np.load(AQ / 'telas.npz'); nu, nv = int(D['nu']), int(D['nv']); uu, vv = D['u'], D['v']; FQ = [(r * nu + c, (r + 1) * nu + c, (r + 1) * nu + c + 1, r * nu + c + 1) for r in range(nv - 1) for c in range(nu - 1)]
def normales(P): Q = P.reshape(nv, nu, 3); a = np.gradient(Q, axis=1); b = np.gradient(Q, axis=0); n = np.cross(a, b); n /= np.linalg.norm(n, axis=2, keepdims=True); n *= -np.sign(n[..., 1:2].mean()); return n.reshape(-1, 3)
MS = (1.06, 1.0, .86); CIN = [(.95, .76, .34), (.90, .87, .80), (.85, .55, .13), (.90, .87, .80), (.95, .76, .34)]
def mandil(i):
    c, b = PUESTOS[i]; g = G[(c, b)]; M = mat(f'tela{i}', (1, 1, 1), .88, img=TX / f'tela{i}.png', grano=420, gf=.10); M.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .25; cin = mat(f'cinta{i}', CIN[i], .85, grano=300)
    P = D[f'p{(0, 4, 0, 3, 4)[i]}'].reshape(nv, nu, 3).copy(); P = (P[:, ::-1] * [-1, 1, 1] if i in (1, 2) else P).reshape(-1, 3).copy()
    Q = P.reshape(nv, nu, 3); y = Q[:, :, 1].copy()
    for _ in range(60): y[1:-1, 1:-1] = (y[:-2, 1:-1] + y[2:, 1:-1] + y[1:-1, :-2] + y[1:-1, 2:]) / 4
    U_, V_ = uu.reshape(nv, nu), vv.reshape(nv, nu); k_ = np.clip((.62 - np.abs(U_)) / .18, 0, 1) * np.clip((V_ - .24) / .08, 0, 1) * np.clip((.84 - V_) / .10, 0, 1); Q[:, :, 1] = Q[:, :, 1] * (1 - k_) + y * k_; P = Q.reshape(-1, 3)  # el peso de lo que carga plancha la zona de la bolsa
    L, R = P[0], P[nu - 1]; sube = .115; off = np.array([-(L[0] + R[0]) / 2, .062, COLG - sube - (L[2] + R[2]) / 2]); P += off; P[:, 2] = P[:, 2] - COLG + COLG / MS[2]; m = vacio(par=g); m.scale = MS
    N = normales(P); o = malla(f'mandil{i}', P, FQ, M, m, D['uv']); x = o.modifiers.new('s', 'SOLIDIFY'); x.thickness = .0022; x.offset = 0; x = o.modifiers.new('ss', 'SUBSURF'); x.levels = 0; x.render_levels = 1
    L, R = P[0], P[nu - 1]; y0 = -.005; CG = COLG / MS[2]
    curva('cuello', [L + [.004, 0, -.02], L, L * .6 + np.array([-.012, y0, CG]) * .4, (-.014, y0, CG - .012), (0, y0, CG + .004), (.014, y0, CG - .012), R * .6 + np.array([.012, y0, CG]) * .4, R, R + [-.004, 0, -.02]], .0012, cin, m, .0085)
    fila = int(np.argmin(np.abs(np.linspace(0, 1, nv) * .74 - .33)))
    for s, col in ((-1, 0), (1, nu - 1)):
        q = P[fila * nu + col]; l = .30 + .05 * random.random(); curva('cinta', [q, q + [s * .012, -.006, -.02], q + [s * .016, -.010, -.10], q + [s * (.006 + .012 * random.random()), -.004, -.2], q + [s * .012, -.012, -l]], .0011, cin, m, .0075)
    # bolsa: mismo tejido, cosida abajo y a los lados, floja arriba
    U = uu.reshape(nv, nu)[0]; Vv = vv.reshape(nv, nu)[:, 0]; ci = np.where(np.abs(U) <= .46)[0]; ri = np.where((Vv >= .50) & (Vv <= .74))[0]; W = []; UV = []
    for r in ri:
        for c_ in ci: a = (U[c_] / .46); f = (ri[-1] - r) / (ri[-1] - ri[0]); inf = (1 - a * a) ** .6 * f ** (.45 if i < 2 else .7) * (.078 if i < 2 else .036) + .0045; k = r * nu + c_; W.append(P[k] + np.array([0, -1, 0]) * inf + N[k] * .001); UV.append(D['uv'][k] * [1, 1] + [0, .012])
    w = len(ci); bo = malla(f'bolsa{i}', W, [(r * w + c_, (r + 1) * w + c_, (r + 1) * w + c_ + 1, r * w + c_ + 1) for r in range(len(ri) - 1) for c_ in range(w - 1)], M, m, UV); x = bo.modifiers.new('s', 'SOLIDIFY'); x.thickness = .0022; x = bo.modifiers.new('ss', 'SUBSURF'); x.levels = 0; x.render_levels = 1
    co = [W[c_] + np.array([0, -.0016, -.006]) for c_ in range(w)]; curva('orilla', co, .0008, cin, m, .006, 'POLY')
    mid = P[ri[0] * nu + nu // 2]; m['bolsa'] = [float(z) for z in (mid + [0, -.020, 0])]; return m
MA = [mandil(i) for i in range(5)]
# --- lo que cae en cada bolsa
bar = mat('barro', (.42, .13, .045), .42, coat=.35, grano=40, gf=.12); vid = mat('esmalte', (.30, .07, .025), .15, coat=1); pon = mat('ponche', (.30, .05, .015), .08); cana = mat('cana', (.86, .72, .40), .6, grano=60); tej = mat('tejocote', (.85, .36, .05), .35)
def jarro(par, p, giro):
    v = vacio(p, (0, 0, giro), par); v.scale = [1 / z for z in MS]; torno('j', [(0, -.062), (.026, -.062), (.030, -.055), (.043, -.02), (.044, .005), (.037, .032), (.036, .044), (.040, .056), (.036, .055), (.033, .044), (.034, .03), (0, .03)], bar, v); torno('ba', [(.0405, .050), (.0412, .056), (.038, .0585), (.035, .055)], vid, v); torno('pp', [(.0345, .040), (.0, .040)], pon, v)
    a = curva('asa', [(.040, 0, -.022), (.066, 0, -.024), (.076, 0, .006), (.062, 0, .034), (.036, 0, .030)], .0062, bar, v); a.rotation_euler = (0, 0, -.5); cil('cana', .0065, .11, (.012, -.004, .072), cana, (.15, .28, 0), v)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.013, location=(-.012, -.008, .044)); o = bpy.context.object; o.data.materials.append(tej); o.parent = v; suave(o); return v
def celular(par, p):
    v = vacio(p, (math.radians(4), 0, 0), par); v.scale = [1.3 / z for z in MS]; caja('cel', (.094, .011, .190), (0, 0, 0), mat('cel', (.03, .035, .04), .25, .6), .010, par=v, seg=6)
    P = [(-.0425, -.0062, -.0885), (.0425, -.0062, -.0885), (.0425, -.0062, .0885), (-.0425, -.0062, .0885)]; malla('pan', P, [(0, 1, 2, 3)], mat('pan', (1, 1, 1), .12, em=.85, img=TX / 'celular.png'), v, [(0, 0), (1, 0), (1, 1), (0, 1)], False); return v
pap = mat('papel', (.93, .92, .87), .9, grano=70, gf=.2)
def papelito(par, p, s, ang):
    v = vacio(p, (0, ang, 0), par); v.scale = [1.4 / z for z in MS]; w, h = .078, .105; r = np.random.default_rng(s); n = 12; P = [((a - .5) * w, -.004 * math.sin(a * 3 + s) - .010 * max(0, b - .55) ** 1.5 * 4 + (.0035 * abs(b - .5)), (b - .5) * h) for b in np.linspace(0, 1, n) for a in np.linspace(0, 1, n)]
    o = malla('pap', P, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], pap, v); x = o.modifiers.new('s', 'SOLIDIFY'); x.thickness = .0006; curva('dob', [P[6 * n + j] + np.array([0, -.0004, 0]) for j in range(n)], .0004, mat('dob', (.7, .69, .64), .9), v, tipo='POLY'); return v
OBJ = []
for i, (f_, dz) in enumerate(((lambda m, p: jarro(m, p, .3), .020), (lambda m, p: jarro(m, p, -.5), .020), (celular, .060), (lambda m, p: papelito(m, p, 1, .10), .034), (lambda m, p: papelito(m, p, 5, -.13), .034))): b = np.array(MA[i]['bolsa']); p = b + [0, -.014 if i < 2 else -.004, dz]; o = f_(MA[i], tuple(p)); o['z'] = float(p[2]); OBJ.append(o)
def mete(i, on):
    for o in [OBJ[i]] + list(OBJ[i].children): o.hide_render = not on
# --- mesa
mad = mat('madera', (.5, .3, .15), .5, grano=70, gf=.12); t = mad.node_tree; b = t.nodes['Principled BSDF']; tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.1, 11, 6); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.4; no.inputs['Detail'].default_value = 10; no.inputs['Distortion'].default_value = .6; ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .32; ra.color_ramp.elements[0].color = (.36, .20, .095, 1); ra.color_ramp.elements[1].position = .7; ra.color_ramp.elements[1].color = (.66, .45, .25, 1)
for a, c in ((tc.outputs['Object'], mp.inputs[0]), (mp.outputs[0], no.inputs['Vector']), (no.outputs[0], ra.inputs[0])): t.links.new(a, c)
# harina embarrada en la tabla
gn = t.nodes.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 5.5; gn.inputs['Detail'].default_value = 14; gn.inputs['Roughness'].default_value = .68; gr = t.nodes.new('ShaderNodeValToRGB'); gr.color_ramp.elements[0].position = .52; gr.color_ramp.elements[1].position = .74; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.93, .90, .84, 1)
for a, c in ((tc.outputs['Object'], gn.inputs['Vector']), (gn.outputs[0], gr.inputs[0]), (gr.outputs[0], mx.inputs[0]), (ra.outputs[0], mx.inputs[6]), (mx.outputs[2], b.inputs['Base Color'])): t.links.new(a, c)
Z = .845; HON = .7 if TOMA == 'C' else 0; caja('piso', (6, 6, .1), (0, 0, -.2), mat('piso', (.30, .12, .07), .4), 0); caja('zoclo', (5, .06, .3), (0, .0, -.08), mat('zoclo', (.85, .82, .74), .4), 0); caja('tabla', (3.4, .84 + HON, .06), (0, -.44 - HON / 2, Z - .03), mad, .008); caja('faldon', (3.3, .03, .14), (0, -.82 - HON, Z - .13), mad, .004); caja('repisa', (3.3, .7, .04), (0, -.44, .38), mad, .004)
cost = mat('costal', (.80, .74, .62), .95, grano=160, gf=.5)
for x, r_ in ((-.62, .2), (.05, .23), (.70, .19)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=40, ring_count=24, location=(x, -.52, .40 + r_ * .78)); o = bpy.context.object; o.scale = (r_ * 1.12, r_ * .85, r_ * .85); o.data.materials.append(cost); suave(o); tx = bpy.data.textures.new('n', 'CLOUDS'); tx.noise_scale = .5; q = o.modifiers.new('d', 'DISPLACE'); q.texture = tx; q.strength = .16
har = mat('harina', (.95, .935, .90), .95, grano=240, gf=.35)
def monton(x, y, r, h_, s):
    n = 60; q = np.random.default_rng(s); f1, f2 = q.uniform(0, 6, 2); P = []
    for a in np.linspace(-1.5, 1.5, n):
        for c in np.linspace(-1.5, 1.5, n): an = math.atan2(c, a); d = math.hypot(a, c) / (1 + .10 * math.sin(3 * an + f1) + .06 * math.sin(7 * an + f2)); P.append((x + a * r, y + c * r, Z + h_ * math.exp(-(d * 1.5) ** 2 * 1.2) * (1 + .05 * math.sin(a * 17 + f1) * math.cos(c * 13)) - .0016 - .001 * d))
    malla('harina', P, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], har)
monton(-.66, -.40, .17, .085, 1); monton(-.40, -.62, .07, .014, 2)
# charola ovalada, vacia: solo queda el anillo de harina donde iba la rosca
ch = mat('charola', (.60, .60, .58), .30, 1, grano=22, gf=.05); CH = (.30, -.45); k = 72; pf = [(0, .004), (.80, .004), (.94, .007), (1.0, .026), (1.03, .027), (1.04, .024), (.98, .002), (.80, .0), (0, .0)]
charola = vacio((*CH, Z)); malla('charola', [(a_ * .44 * math.cos(2 * math.pi * i / k), a_ * .235 * math.sin(2 * math.pi * i / k), z) for a_, z in pf for i in range(k)], [(a * k + i, a * k + (i + 1) % k, (a + 1) * k + (i + 1) % k, (a + 1) * k + i) for a in range(len(pf) - 1) for i in range(k)], ch, charola)
hz = mat('polvo', (.95, .935, .90), .95, grano=240, gf=.3); t = hz.node_tree; b = t.nodes['Principled BSDF']; at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'a'; no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 60; no.inputs['Detail'].default_value = 8; mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 1.0; mm = t.nodes.new('ShaderNodeMapRange'); mm.inputs['From Min'].default_value = .50; mm.inputs['From Max'].default_value = .80
tc = t.nodes.new('ShaderNodeTexCoord'); s_ = t.nodes.new('ShaderNodeMath'); s_.operation = 'MULTIPLY'; t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(at.outputs['Fac'], s_.inputs[0]); t.links.new(no.outputs[0], s_.inputs[1]); mm.inputs['From Min'].default_value = .36; mm.inputs['From Max'].default_value = .66; no.inputs['Scale'].default_value = 26; no.inputs['Detail'].default_value = 12; no.inputs['Roughness'].default_value = .72; t.links.new(s_.outputs[0], mm.inputs[0]); t.links.new(mm.outputs[0], b.inputs['Alpha'])
rr = np.linspace(.0, .93, 40); P = [(a_ * .44 * math.cos(2 * math.pi * i / k), a_ * .235 * math.sin(2 * math.pi * i / k), .0052) for a_ in rr for i in range(k)]; po = malla('polvo', P, [(a * k + i, a * k + (i + 1) % k, (a + 1) * k + (i + 1) % k, (a + 1) * k + i) for a in range(len(rr) - 1) for i in range(k)], hz, charola); al = np.repeat(.98 * (1 / (1 + np.exp((rr - .37) / .018)) + 1 / (1 + np.exp(-(rr - .77) / .018))) * np.clip((.95 - rr) / .06, 0, 1) + .22, k); po.data.attributes.new('a', 'FLOAT', 'POINT').data.foreach_set('value', al.astype(np.float32))
# rodillo
ro = mat('rodillo', (.64, .42, .22), .42, grano=50, gf=.06, coat=.1); RX0, RY0 = -.20, -.70; rod = vacio((RX0, RY0 - .055, Z + .031)); eje = vacio((0, 0, 0), (0, math.radians(90), 0), rod); giro = vacio((0, 0, 0), (0, 0, 0), eje)
torno('ro', [(0, -.17), (.027, -.17), (.031, -.162), (.031, .162), (.027, .17), (0, .17)], ro, giro); [torno('ma', [(0, s * .17), (.010, s * .17), (.012, s * .19), (.0165, s * .225), (.0155, s * .26), (.008, s * .275), (0, s * .276)], mat('mango', (.50, .10, .05), .35, coat=.4), giro) for s in (-1, 1)]; malla('veta', [(.0313 * math.cos(a), .0313 * math.sin(a), z) for z in (-.15, .15) for a in np.linspace(0, .22, 6)], [(i, i + 1, i + 7, i + 6) for i in range(5)], mat('veta', (.40, .22, .10), .5), giro)
# tazon con fruta cubierta: la rosca que no se hizo
torno('tazon', [(0, .004), (.045, .004), (.05, .0), (.055, .006), (.088, .055), (.098, .082), (.102, .083), (.103, .079), (.092, .050), (.05, .012), (0, .012)], mat('loza', (.93, .91, .85), .2, coat=.7), p=(.92, -.62, Z)); tiras = [mat('t1', (.72, .03, .03), .3, coat=.6), mat('t2', (.05, .36, .08), .3, coat=.6), mat('t3', (.93, .55, .08), .3, coat=.6)]
for i in range(34): caja('ti', (.05, .011, .008), (.92 + rg.normal(0, .032), -.62 + rg.normal(0, .032), Z + .055 + .022 * rg.random() + i * .0006), tiras[i % 3], .003, tuple(rg.uniform(-.5, .5, 2)) + (rg.uniform(0, 3),))
# --- letras de madera pintada sobre el muro
if K.get('letras', '0') == '1':
    cr = mat('letra', (.95, .50, .04), .45, coat=.3, grano=60, gf=.08); cb = mat('letra2', (.96, .94, .88), .5, coat=.2, grano=60, gf=.08); fo = bpy.data.fonts.load(str(AQ / 'fuentes/Shrikhand.ttf'))
    for tx_, z, an, M in (('Lunes 4 de enero', 3.02, .98, cb), ('Somos 3 de 8', 2.80, 1.60, cr)):
        c = bpy.data.curves.new('t', 'FONT'); c.body = tx_; c.font = fo; c.size = .2; c.extrude = .011; c.bevel_depth = .003; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(M); o = bpy.data.objects.new('t', c); COL.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); bpy.context.view_layer.update(); o.scale = [an / o.dimensions.x] * 3; o.location = (-.02, -.030, z)
# --- etiqueta del final, cuelga del gancho que quedo vacio
eti = vacio((0, 0, 0), par=G[(2, 1)]); EW, EH = 1.07, .62
def pon_etiqueta():
    zc = COLG - .045 - EH / 2; malla('eti', [(-EW / 2, -.045, zc - EH / 2), (EW / 2, -.045, zc - EH / 2), (EW / 2, -.045, zc + EH / 2), (-EW / 2, -.045, zc + EH / 2)], [(0, 1, 2, 3)], mat('eti', (1, 1, 1), .9, img=TX / 'etiqueta.png'), eti, [(0, 0), (1, 0), (1, 1), (0, 1)], False); caja('etc', (EW, .004, EH), (0, -.0425, zc), mat('carton', (.7, .55, .35), .9), .002, par=eti)
    hi = mat('hilo', (.80, .22, .10), .8); yo = zc + EH / 2 - .035; curva('hilo', [(-.004, -.049, yo), (-.012, -.052, yo + .03), (-.012, -.02, COLG), (0, -.006, COLG + .008), (.012, -.02, COLG), (.012, -.052, yo + .03), (.004, -.049, yo)], .0032, hi, eti); cil('ojal', .017, .006, (0, -.0465, yo), ace, (math.pi / 2, 0, 0), eti, .001)
# --- luz: sol bajo que entra por la puerta (a la izquierda, atras de la camara) y cielo de mañana
sol = bpy.data.lights.new('sol', 'SUN'); sol.energy = 4.6 if K.get('luz', 'sol') == 'sol' else 0; sol.angle = math.radians(1.6); sol.color = (1, .80, .55); so = bpy.data.objects.new('sol', sol); COL.objects.link(so); so.rotation_euler = V((.62, 1.0, -.50)).to_track_quat('-Z', 'Y').to_euler()
ar = bpy.data.lights.new('puerta', 'AREA'); ar.energy = 42; ar.size = 3.2; ar.color = (.80, .92, 1); ao = bpy.data.objects.new('puerta', ar); COL.objects.link(ao); ao.location = (-1.2, -5.2, 2.6); ao.rotation_euler = (V((0, 0, 1.9)) - ao.location).to_track_quat('-Z', 'Y').to_euler()
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.72, .86, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .22
# --- camaras: posicion, mira, ancho del cuadro en metros a la distancia de la mira, desplazamiento vertical, diafragma
CAM = dict(A=((0, -5.2, 2.36), (0, 0, 2.36), 2.12, -.262, 0), M=((-.16, -2.45, 1.62), (-.10, -.45, 1.02), 1.06, 0, 9), P=((-.50, -3.4, 2.16), (-.50, 0, 2.16), 1.16, 0, 0), T=((.62, -1.7, 2.12), (.752, 0, 2.115), .44, 0, 10),
           Q=((-.25, -3.8, 1.40), (-.25, 0, 1.28), 1.46, 0, 0), C=((.28, -1.85, 2.45), (.28, -.50, .85), 1.10, 0, 11))
pos, mira, an, dy, fst = CAM[TOMA]; cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); COL.objects.link(co); S.camera = co; co.location = pos; co.rotation_euler = (V(mira) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; dist = (V(mira) - V(pos)).length; cd.lens = 36 * dist / an; cd.shift_y = dy; cd.clip_end = 50
if fst: cd.dof.use_dof = True; cd.dof.focus_distance = dist; cd.dof.aperture_fstop = fst
S.render.engine = 'CYCLES'; S.cycles.samples = int(K.get('n', 32)); S.cycles.use_denoising = True; S.cycles.seed = 5; S.cycles.max_bounces = 6; S.cycles.sample_clamp_indirect = 5; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .02; S.render.use_persistent_data = True; S.render.threads_mode = 'FIXED'; S.render.threads = int(K.get('hilos', 2))
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, int(K.get('esc', 100)); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .0; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.compression = 20
if 'caja' in K: x0, y0, x1, y1 = map(float, K['caja'].split(',')); S.render.use_border = True; S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0 / 1080, x1 / 1080, 1 - y1 / 1920, 1 - y0 / 1920
def pinta(n): S.render.filepath = str(SAL / f'{n}.png'); bpy.ops.render.render(write_still=True)
exec(open(AQ / 'secuencias.py').read())
