"""Entrada de la planta: muro, letrero de hora, reloj, marco de aluminio y piso. Aqui NO va la gente (la pone reel.py detras del vidrio).
python escena.py <salida.png> <toma A|C|D> [muestras] [giro del letrero 0..180] [recorte x0 x1 y0 y1 en 0..1, y desde abajo]
Todo en metros; y hacia adentro = -camara. El vidrio es un plano que alumbra; en reel.py se sustituye por el amanecer con gente."""
import bpy, sys, math, json, os
from mathutils import Vector
sal, toma = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 96; GIRO = float(sys.argv[4]) if len(sys.argv) > 4 else 0; REC = [float(x) for x in sys.argv[5:9]]
AQ = os.path.dirname(os.path.abspath(__file__)); CAM = json.load(open(AQ + '/camaras.json'))[toma]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection
def mat(n, c, r=.5, m=0, em=0, grano=0, gf=.15, mancha=0, coat=0):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; b.inputs['Coat Weight'].default_value = coat
    if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
    tx = t.nodes.new('ShaderNodeTexCoord')
    if grano: no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = grano; no.inputs['Detail'].default_value = 6; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = gf; bu.inputs['Distance'].default_value = .004; t.links.new(tx.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal'])
    if mancha:  # desgaste: manchas de color y de brillo
        no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 10; no.inputs['Roughness'].default_value = .65; mx = t.nodes.new('ShaderNodeMapRange'); mx.inputs['From Min'].default_value = .3; mx.inputs['From Max'].default_value = .7; mx.inputs['To Min'].default_value = 1 - mancha; mx.inputs['To Max'].default_value = 1 + mancha; mu = t.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; mu.inputs[0].default_value = c; t.links.new(tx.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], mx.inputs[0]); t.links.new(mx.outputs[0], mu.inputs['Scale']); t.links.new(mu.outputs[0], b.inputs['Base Color'])
        mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = max(r - .16, .04); mr.inputs['To Max'].default_value = r + .16; t.links.new(no.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], b.inputs['Roughness'])
    return M
def caja(d, p, M, bev=.004, rot=(0, 0, 0), par=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(scale=True); o.location = p; o.rotation_euler = rot; o.data.materials.append(M)
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = min(bev, min(d) * .45); x.segments = 3; bpy.ops.object.shade_auto_smooth(angle=.7)
    if par: o.parent = par
    return o
def cil(r, h, p, M, rot=(math.pi / 2, 0, 0), par=None, bev=.004, v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v); o = bpy.context.object; o.location = p; o.rotation_euler = rot; o.data.materials.append(M)
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 3; bpy.ops.object.shade_auto_smooth(angle=.7)
    if par: o.parent = par
    return o
def vacio(p): o = bpy.data.objects.new('v', None); COL.objects.link(o); o.location = p; return o
def letra(t, tam, p, M, f='BarlowCondensed-600', rot=(math.pi / 2, 0, 0), par=None, esp=1, al='CENTER'):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = tam; c.font = bpy.data.fonts.load(AQ + f'/fuentes/{f}.ttf', check_existing=True); c.align_x = al; c.align_y = 'CENTER'; c.space_character = esp; c.extrude = .0008; c.materials.append(M); o = bpy.data.objects.new('t', c); COL.objects.link(o); o.location = p; o.rotation_euler = rot
    if par: o.parent = par
    return o
muro = mat('muro', (.105, .118, .070), .62, grano=70, gf=.35, mancha=.16); zoc = mat('zoclo', (.055, .060, .040), .5, grano=60, mancha=.1); alu = mat('aluminio', (.17, .165, .135), .36, .85, grano=200, gf=.05); piso = mat('piso', (.115, .108, .085), .20, grano=9, gf=.10, mancha=.22, coat=.25)
crema = mat('crema', (.66, .58, .41), .55, grano=120, gf=.1, mancha=.05); tinta = mat('tinta', (.028, .030, .018), .55); lam = mat('lamina', (.050, .056, .034), .42, .2, grano=90, gf=.1, mancha=.12); claro = mat('claro', (.62, .56, .42), .6); cromo = mat('cromo', (.55, .52, .45), .22, 1); ocre = mat('ocre', (.42, .235, .05), .5); neg = mat('negro', (.012, .012, .01), .4)
# muro de arriba, vigas y marco
caja((9, .16, 3.4), (0, .10, 3.98), muro, 0); caja((9, .20, .085), (0, .06, 2.245), alu, .006); caja((9, .015, .012), (0, -.05, 2.29), neg, 0)
for x in (-4.4, -3.15, -1.9, -.65, .65, 1.9, 3.15, 4.4):
    caja((.052, .11, 2.2), (x, .0, 1.10), alu, .005)
    for g in (-1, 1): caja((.008, .118, 2.2), (x + g * .030, 0, 1.10), neg, 0)
caja((9, .12, .10), (0, 0, .05), alu, .006)
for x in range(-7, 8): caja((.004, .003, 3.4), (x * .62 + .2, .019, 3.98), neg, 0)  # juntas del muro
# tubo conduit que baja al reloj
cil(.011, 2.8, (.98, -.0, 4.06), alu, (0, 0, 0), bev=0); caja((.05, .03, .02), (.98, .005, 2.95), alu, .003)
# piso con juntas
caja((12, 12, .1), (0, -5, -.05), piso, 0)
for y in (-.9, -2.4, -3.9): caja((12, .006, .003), (0, y, -.0005), neg, 0)
for x in (-2.1, 0.2, 2.5): caja((.006, 9, .003), (x, -4.6, -.0005), neg, 0)
# letrero: HORA DE ENTRADA + tarjetas colgadas de argollas
L = vacio((-.44, -.02, 2.655)); caja((1.02, .035, .56), (0, 0, 0), lam, .012, par=L); caja((1.0, .004, .54), (0, -.0185, 0), lam, 0, par=L)
for sx in (-1, 1):
    for sy in (-1, 1): cil(.009, .006, (sx * .475, -.022, sy * .245), cromo, par=L, bev=.002, v=24)
letra('HORA DE ENTRADA', .104, (0, -.0215, .195), claro, par=L, esp=1.09)
def tarjeta(t, x, an, giro=0, prof=0):
    e = vacio((x, -.034 - prof, .098)); e.parent = L; e.rotation_euler = (math.radians(-giro), 0, 0); caja((an, .0045, .285), (0, 0, -.152), crema, .002, par=e)
    if t: letra(t, .295, (0, -.0032, -.158), tinta, par=e)
    return e
def argollas(x, an):
    for g in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.013, minor_radius=.0022, location=(x + g * an * .3, -.034, .102), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(cromo); o.parent = L; bpy.ops.object.shade_smooth()
tarjeta('7', -.30, .20); argollas(-.30, .20)
for z in (-.005, -.105): cil(.017, .006, (-.155, -.022, z), claro, par=L, bev=.002, v=32)
tarjeta('10', .13, .36, 0, 0)
if GIRO < 179: tarjeta('00', .13, .36, GIRO, .006)
else: tarjeta('', .13, .36, 0, -.005)
argollas(.13, .36)
# reloj de pared 7:10
K = vacio((.55, -.0, 2.655)); R = .245; cil(R, .05, (0, 0, 0), neg, par=K, bev=.012); cil(R - .018, .052, (0, -.001, 0), crema, par=K, bev=.001)
for i in range(60): a = i * math.pi / 30; l, w = ((.034, .009) if i % 5 == 0 else (.013, .0032)); caja((w, .002, l), (math.sin(a) * (R - .030 - l / 2), -.0275, math.cos(a) * (R - .030 - l / 2)), tinta, 0, (0, a, 0), K)
for h in (12, 3, 6, 9): a = h * math.pi / 6; letra(str(h), .062, (math.sin(a) * .143, -.028, math.cos(a) * .143), tinta, par=K)
def mano(a, l, w, y, col, m=.03): a = math.radians(a); caja((w, .003, l + m), (math.sin(a) * (l - m) / 2, y, math.cos(a) * (l - m) / 2), M_ if False else col, .001, (0, a, 0), K)
mano(215, .115, .015, -.034, tinta); mano(60, .172, .010, -.039, tinta); cil(.013, .02, (0, -.036, 0), tinta, par=K, bev=.002, v=32)
bpy.ops.mesh.primitive_torus_add(major_radius=R - .006, minor_radius=.010, location=(0, -.026, 0), rotation=(math.pi / 2, 0, 0), major_segments=128); o = bpy.context.object; o.data.materials.append(cromo); o.parent = K; bpy.ops.object.shade_smooth()
# el vidrio alumbra: mas claro y ocre abajo
V = bpy.data.materials.new('vidrio'); V.use_nodes = True; t = V.node_tree; t.nodes.clear(); ou = t.nodes.new('ShaderNodeOutputMaterial'); em = t.nodes.new('ShaderNodeEmission'); tc = t.nodes.new('ShaderNodeTexCoord'); se = t.nodes.new('ShaderNodeSeparateXYZ'); ra = t.nodes.new('ShaderNodeValToRGB'); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = 2.2
ra.color_ramp.elements[0].color = (.92, .62, .27, 1); ra.color_ramp.elements[1].color = (.50, .52, .40, 1); em.inputs['Strength'].default_value = 1.5
for a, b in ((tc.outputs['Object'], se.inputs[0]), (se.outputs[2], mr.inputs[0]), (mr.outputs[0], ra.inputs[0]), (ra.outputs[0], em.inputs[0]), (em.outputs[0], ou.inputs[0])): t.links.new(a, b)
me = bpy.data.meshes.new('v'); me.from_pydata([(-4.4, .0, .1), (4.4, .0, .1), (4.4, .0, 2.2), (-4.4, .0, 2.2)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('v', me); COL.objects.link(o); me.materials.append(V)
# luces: tubo frio del pasillo + relleno calido
def luz(p, d, e, c, t): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.shape = 'RECTANGLE'; l.size, l.size_y = t; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = p; o.rotation_euler = (Vector(d) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
luz((-1.5, -2.6, 3.9), (-.2, 0, 2.55), 60, (.93, 1, .86), (1.6, .25)); luz((2.4, -1.6, 3.5), (.4, 0, 2.6), 12, (1, .78, .48), (.5, .5))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .11, .08, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
# camara igual a la de pinta.Cam, con 10% de margen
MG = 1.1; D, W, cx, yh, E = CAM['D'], CAM['W'] * MG, CAM['cx'], CAM['yh'], CAM.get('E', 1.35); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); COL.objects.link(o); S.camera = o; o.location = (cx, -D, E); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.angle = 2 * math.atan(W / 2 / D)
rw, rh = 1188, 2112; c.shift_y = ((yh - 960) * 1.0 / 1080 / MG) * rw / max(rw, rh) if False else (yh - 960) / 1080 / MG; c.shift_x = 0
S.render.engine = 'CYCLES'; S.cycles.samples = N; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.render.resolution_x, S.render.resolution_y = rw, rh; S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('HILOS', 4)); S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_depth = '16'; S.render.filepath = sal
if REC: S.render.use_border = True; S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = REC
bpy.ops.render.render(write_still=True)
