"""Escritorio de noche (escena propia, sin foto ni caras). python escena.py <salida> <A|P|B|C> [muestras] [escala%]
A: libreta + telefono descolgado · P: acercamiento al telefono · B: libreta + calculadora · C: igual que A, ya colgado.
Guarda <toma>.png y <toma>.json (esquinas en pixeles de libreta, pantalla del telefono y de la calculadora)."""
import bpy, sys, math, json, random
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view as w2c
sal, toma = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 160; ESC = int(sys.argv[4]) if len(sys.argv) > 4 else 100
random.seed(28)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; COL = S.collection
def mat(n, c, r=.5, m=0, em=None, fz=0, **k):
    M = bpy.data.materials.new(n); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
    if k.get('coat'): b.inputs['Coat Weight'].default_value = k['coat']
    if k.get('grano'):  # textura fina: nada queda liso de computadora
        t = M.node_tree; tx = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = k['grano']; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = k.get('gf', .15); bu.inputs['Distance'].default_value = .01
        t.links.new(tx.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal'])
    return M
def caja(n, d, p, M, bev=.04, rot=(0, 0, 0), par=None, seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; o.scale = d; bpy.ops.object.transform_apply(scale=True)
    o.location = p; o.rotation_euler = rot; o.data.materials.append(M)
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = min(bev, min(d) * .49); x.segments = seg; x.limit_method = 'NONE'
    for f in o.data.polygons: f.use_smooth = True
    if par: o.parent = par
    return o
def cil(n, r, h, p, M, rot=(0, 0, 0), par=None, bev=.02, v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v); o = bpy.context.object; o.name = n; o.location = p; o.rotation_euler = rot; o.data.materials.append(M)
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 3
    bpy.ops.object.shade_auto_smooth(angle=.7)
    if par: o.parent = par
    return o
def curva(n, pts, r, M, cyc=False):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    s.use_smooth = True; o = bpy.data.objects.new(n, c); COL.objects.link(o); c.materials.append(M); return o
def vacio(p, rot=(0, 0, 0)):
    o = bpy.data.objects.new('v', None); COL.objects.link(o); o.location = p; o.rotation_euler = rot; return o
def letra(t, tam, p, M, par, al='CENTER'):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = tam; c.align_x = al; c.align_y = 'CENTER'; c.materials.append(M); o = bpy.data.objects.new('t', c); COL.objects.link(o); o.location = p; o.parent = par; return o
# --- materiales
mad = mat('madera', (.2, .09, .04), .38, coat=.25); t = mad.node_tree; b = t.nodes['Principled BSDF']
tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, 3.2, 1); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 12; no.inputs['Distortion'].default_value = .9
no2 = t.nodes.new('ShaderNodeTexNoise'); no2.inputs['Scale'].default_value = 1.3; no2.inputs['Detail'].default_value = 8
ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .3; ra.color_ramp.elements[0].color = (.035, .014, .007, 1); ra.color_ramp.elements[1].position = .72; ra.color_ramp.elements[1].color = (.23, .1, .042, 1)
rr = t.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .26; rr.inputs['To Max'].default_value = .55; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .12; bu.inputs['Distance'].default_value = .02
for a, c in ((tc.outputs['Object'], mp.inputs[0]), (mp.outputs[0], no.inputs['Vector']), (no.outputs[0], ra.inputs[0]), (ra.outputs[0], b.inputs['Base Color']), (tc.outputs['Object'], no2.inputs['Vector']), (no2.outputs[0], rr.inputs[0]), (rr.outputs[0], b.inputs['Roughness']), (no.outputs[0], bu.inputs['Height']), (bu.outputs[0], b.inputs['Normal'])): t.links.new(a, c)
neg = mat('plastico', (.022, .024, .03), .42, grano=90, gf=.25); neg2 = mat('plastico2', (.05, .054, .065), .5, grano=120, gf=.2); tec = mat('tecla', (.16, .165, .18), .45, grano=60)
bla = mat('marca', (.75, .74, .7), .6); lcd = mat('lcd', (.8, .3, .045), .3, em=.32); cal = mat('lcdcalc', (.42, .44, .36), .25); cromo = mat('cromo', (.7, .7, .7), .18, 1)
loza = mat('loza', (.62, .56, .46), .22, coat=.6, grano=8, gf=.12); cafe = mat('cafe', (.018, .007, .003), .06); hueso = mat('calc', (.5, .47, .4), .5, grano=80); rojo = mat('teclar', (.5, .13, .04), .5); gris = mat('teclag', (.09, .09, .1), .5)
papel = mat('papel', (.86, .8, .68), .85); im = bpy.data.images.load(sys.argv[0].rsplit('/', 1)[0] + '/papel.png'); t = papel.node_tree; ti = t.nodes.new('ShaderNodeTexImage'); ti.image = im; t.links.new(ti.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
# --- escritorio
caja('mesa', (11, 7.6, .35), (0, .1, -.175), mad, .05)
# --- libreta
PW, PH = 2.62, 3.15; pad = vacio((-.12, -1.5, 0), (0, 0, math.radians(3)))
for i in range(7): caja('hojas', (PW + random.uniform(-.012, .012), PH + random.uniform(-.012, .012), .026), (random.uniform(-.008, .008), random.uniform(-.008, .008), .02 + i * .027), mat('h', (.78, .72, .6), .9), .004, (0, 0, random.uniform(-.004, .004)), pad)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=48, size=1); hoja = bpy.context.object; hoja.scale = (PW, PH, 1); bpy.ops.object.transform_apply(scale=True)
HZ = .205
for v in hoja.data.vertices:  # una esquina apenas levantada
    d = max(0, (v.co.x / PW + .5) + (-v.co.y / PH + .5) - 1.62); v.co.z += .55 * d * d * 2.2
hoja.location = (0, 0, HZ); hoja.parent = pad; hoja.data.materials.append(papel)
for f in hoja.data.polygons: f.use_smooth = True
caja('pasta', (PW + .06, PH + .06, .02), (0, 0, .0), gris, .005, par=pad)
caja('lomo', (PW + .04, .2, .235), (0, PH / 2 - .06, .11), mat('lomo', (.22, .035, .02), .6, grano=50), .02, par=pad)
# --- telefono
tel = vacio((.62, 1.25, 0), (0, 0, math.radians(-7))); cu = vacio((0, 0, .3), (math.radians(15), 0, 0)); cu.parent = tel
caja('cuerpo', (2.25, 1.85, .3), (0, 0, .05), neg, .1, par=cu, seg=6); caja('base', (2.05, 1.5, .4), (0, .12, .16), neg2, .06, par=tel)
caja('cama', (.66, 1.78, .05), (-.72, 0, .2), neg2, .03, par=cu)
for y in (.6, -.6): caja('copa', (.5, .44, .08), (-.72, y, .2), neg, .035, par=cu, seg=6); cil('hoyo', .15, .03, (-.72, y, .243), gris, par=cu)
caja('gancho', (.1, .14, .1), (-.72, .3, .25), tec, .02, par=cu)
caja('marco', (1.36, .56, .05), (.36, .52, .21), neg2, .03, par=cu); LW, LH = 1.2, .42
bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.scale = (LW, LH, 1); pl.location = (.36, .52, .24); pl.parent = cu; pl.data.materials.append(lcd)
for i, k in enumerate('123456789*0#'):
    x, y = .08 + (i % 3) * .28, .06 - (i // 3) * .225; caja('k', (.22, .16, .09), (x, y, .23), tec, .03, par=cu); letra(k, .115, (x, y, .278), bla, cu)
for i in range(4): caja('f', (.2, .1, .06), (.89, .05 - i * .225, .22), neg2 if i else rojo, .025, par=cu)
def auricular(par, p, rot):
    a = vacio(p, rot); a.parent = par
    caja('mango', (.3, 1.3, .2), (0, 0, .24), neg, .09, par=a, seg=6)
    for y in (.6, -.6): caja('bocina', (.46, .42, .3), (0, y, .15), neg, .11, par=a, seg=6)
    return a
if toma == 'C': auricular(cu, (-.72, 0, .24), (0, 0, 0))
# cable en espiral
def espiral(a, n, r):
    P = []; m = 1600
    for i in range(m):
        u = i / (m - 1); k = u * (len(a) - 1); j = min(int(k), len(a) - 2); f = k - j
        q = [a[max(j - 1, 0)], a[j], a[j + 1], a[min(j + 2, len(a) - 1)]]
        c = lambda f: .5 * ((2 * q[1]) + (q[2] - q[0]) * f + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * f * f + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * f ** 3)
        p = c(f); d = (c(min(f + .01, 1)) - c(max(f - .01, 0))).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); w = d.cross(s); g = u * n * 2 * math.pi
        P.append(p + (s * math.cos(g) + w * math.sin(g)) * r)
    return P
V = Vector
if toma == 'C': cam = [V((-.45, .65, .2)), V((-.85, .35, .13)), V((-1.35, .3, .13)), V((-1.75, .75, .13)), V((-1.35, 1.5, .13)), V((-.75, 1.9, .13)), V((-.3, 1.95, .25))]
else: cam = [V((-.45, .75, .2)), V((-.95, .35, .13)), V((-1.65, .2, .13)), V((-2.1, -.7, .16)), V((-2.35, -2.0, .75)), V((-2.6, -3.2, 2.1)), V((-2.7, -4.2, 3.4))]
curva('cable', espiral(cam, 62 if toma == 'C' else 74, .085), .026, neg2)
# --- taza
tz = vacio((-1.55, 1.75, 0)); perf = [(.0, .04), (.33, .04), (.37, .1), (.4, .8), (.375, .8), (.345, .12), (0, .1)]
me = bpy.data.meshes.new('taza'); K = 72; me.from_pydata([(r * math.cos(2 * math.pi * k / K), r * math.sin(2 * math.pi * k / K), z) for r, z in perf for k in range(K)], [], [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(len(perf) - 1) for k in range(K)])
o = bpy.data.objects.new('taza', me); COL.objects.link(o); me.materials.append(loza); o.parent = tz; [setattr(f, 'use_smooth', True) for f in me.polygons]; x = o.modifiers.new('b', 'BEVEL'); x.width = .012; x.segments = 3
cil('cafe', .36, .02, (0, 0, .6), cafe, par=tz, bev=0)
q = curva('asa', [(.38 + .24 * math.sin(a), 0, .43 + .24 * math.cos(a)) for a in [math.pi * i / 24 for i in range(25)]], .05, loza); q.parent = tz; tz.rotation_euler[2] = math.radians(150)
# --- calculadora
ca = vacio((2.02, -1.25, .0), (0, 0, math.radians(-9))); cc = vacio((0, 0, .12), (math.radians(4), 0, 0)); cc.parent = ca
caja('calc', (1.22, 1.95, .2), (0, 0, 0), hueso, .07, par=cc, seg=6); caja('calcm', (1.06, .5, .04), (0, .66, .1), gris, .03, par=cc); CW, CH = .96, .34
bpy.ops.mesh.primitive_plane_add(size=1); cp = bpy.context.object; cp.scale = (CW, CH, 1); cp.location = (0, .66, .1235); cp.parent = cc; cp.data.materials.append(cal)
for i, k in enumerate(['C', '%', '/', 'x', '7', '8', '9', '-', '4', '5', '6', '+', '1', '2', '3', '=', '0', '00', '.', '=']):
    x, y = -.39 + (i % 4) * .26, .25 - (i // 4) * .27; caja('ck', (.21, .2, .09), (x, y, .12), rojo if i in (0,) else gris if i % 4 == 3 or i < 4 else tec, .035, par=cc); letra(k, .11, (x, y, .167), bla, cc)
# --- pluma
pn = vacio((.35, -3.42, .09), (0, math.radians(90), math.radians(8))); cil('pl', .055, 1.25, (0, 0, 0), mat('pluma', (.02, .04, .13), .25, coat=.5), par=pn, bev=.01); cil('pp', .05, .16, (0, 0, .7), cromo, par=pn, bev=.02); cil('tapa', .062, .5, (0, 0, -.45), mat('pluma2', (.02, .04, .13), .25, coat=.5), par=pn, bev=.01); caja('clip', (.02, .03, .42), (-.075, 0, -.45), cromo, .008, par=pn)
# papelitos
caja('nota', (.74, .74, .01), (-2.1, .55, .012), mat('nota', (.75, .5, .12), .9), 0, (0, 0, .2))
# --- oficina vacia al fondo
piso = mat('piso', (.02, .025, .04), .35); caja('piso', (90, 90, .1), (0, 40, -7.4), piso, 0); caja('muro', (90, .4, 14), (0, 52, -6), mat('muro', (.03, .04, .07), .8), 0)
vid = mat('ciudad', (.015, .03, .08), .5, em=.6)
for i in range(6): caja('ventana', (9, .1, 13), (-28 + i * 11, 51.6, 3.5), vid, 0)
luces = [mat('l1', (1, .55, .2), .5, em=26), mat('l2', (1, .78, .5), .5, em=20), mat('l3', (.35, .55, 1), .5, em=14)]
for i in range(150):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(.06, .17), segments=10, ring_count=6, location=(random.uniform(-26, 26), 51, random.uniform(-3, 5))); bpy.context.object.data.materials.append(random.choice(luces))
tela = mat('silla', (.12, .15, .21), .8); tabla = mat('mesa2', (.12, .1, .085), .5)
def puesto(x, y, g):
    v = vacio((x, y, -7.35), (0, 0, g)); caja('m2', (9, 4.4, .25), (0, 3.6, 7.2), tabla, .04, par=v); [caja('pata', (.25, 3.6, 7), (s, 3.6, 3.6), neg, .02, par=v) for s in (-4.1, 4.1)]
    caja('mon', (4.2, .2, 2.6), (0, 4.2, 9.4), neg, .05, par=v); caja('monp', (.4, .3, 1.2), (0, 4.4, 7.9), neg, .02, par=v)
    s = vacio((.8, .2, 0), (0, 0, random.uniform(-.5, .5))); s.parent = v
    caja('asiento', (3.6, 3.5, .5), (0, 0, 4.4), tela, .22, par=s, seg=6); caja('resp', (3.4, .4, 4.2), (0, -1.75, 7.6), tela, .2, (.12, 0, 0), s, 6); cil('poste', .2, 4, (0, 0, 2.2), cromo, par=s)
    for k in range(5): a = k * 1.2566; caja('estrella', (1.7, .25, .2), (.8 * math.cos(a), .8 * math.sin(a), .5), neg, .05, (0, 0, a), s)
puesto(-6.2, 17, .05); puesto(5.6, 19, -.04); puesto(-9, 33, 0); puesto(3, 35, 0); puesto(14, 33, 0)
# --- luz
def luz(tipo, p, a, e, c, tam, **k):
    l = bpy.data.lights.new('l', tipo); l.energy = e; l.color = c; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = p; o.rotation_euler = (V(a) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    if tipo == 'SPOT': l.spot_size = k['ang']; l.spot_blend = .75; l.shadow_soft_size = tam
    else: l.size = tam
    return o
luz('SPOT', (-2.9, 2.2, 6.0), (.0, -.55, 0), 2300, (1, .62, .29), .32, ang=math.radians(74))
luz('AREA', (7, 12, 10), (2, 0, 0), 330, (.28, .45, 1), 6); luz('AREA', (-4, 24, 9), (0, 20, -5), 1500, (.3, .47, 1), 9); luz('AREA', (-10, 6, 13), (0, 19, -2), 900, (.35, .5, 1), 5); luz('AREA', (12, 44, 6), (2, 20, -3), 3000, (.3, .45, 1), 10)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.02, .035, .09, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .35
# --- camara
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); COL.objects.link(co); S.camera = co; cd.sensor_fit = 'VERTICAL'; cd.dof.use_dof = True
pos, mira, vf, foco, fst = {'A': ((.05, -5.75, 3.75), (.05, .1, .25), 61, (0, -.2, .2), 1.6), 'C': ((.05, -5.75, 3.75), (.05, .1, .25), 61, (0, -.2, .2), 1.6),
  'P': ((-.55, -2.35, 2.35), (.55, 1.5, .62), 55, (.7, 1.3, .55), 1.0), 'B': ((.52, -4.55, 5.5), (.52, -1.12, .0), 62, (.5, -1.5, .2), 2.2)}[toma]
co.location = pos; co.rotation_euler = (V(mira) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); cd.angle_y = math.radians(vf) if False else cd.angle_y
cd.sensor_height = 24; cd.lens = 12 / math.tan(math.radians(vf) / 2); cd.dof.focus_distance = (V(foco) - V(pos)).length; cd.dof.aperture_fstop = fst / 10 * 1.6; cd.clip_end = 400
S.render.engine = 'CYCLES'; S.cycles.samples = N; S.cycles.use_denoising = True; S.cycles.seed = 5; S.cycles.max_bounces = 7; S.cycles.sample_clamp_indirect = 6
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1296, 2304, ESC; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35
S.render.image_settings.file_format = 'PNG'; S.render.filepath = f'{sal}/{toma}.png'; bpy.context.view_layer.update()
def esq(o, w, h, z=0):
    r = []
    for x, y in ((-w, h), (w, h), (w, -h), (-w, -h)): c = w2c(S, co, o.matrix_world @ V((x / 2, y / 2, z))); r.append([round(c.x * 1080, 2), round((1 - c.y) * 1920, 2)])
    return r
json.dump({'libreta': esq(hoja, PW, PH), 'tel': esq(pl, 1, 1), 'calc': esq(cp, 1, 1)}, open(f'{sal}/{toma}.json', 'w'))
bpy.ops.render.render(write_still=True)
