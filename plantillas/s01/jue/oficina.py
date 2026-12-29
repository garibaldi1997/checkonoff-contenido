"""El escritorio de ella: monitor visto de cerca, taza y ventana desenfocada. La pantalla se deja apagada y su interfaz la pone reel.py.
python oficina.py <salida> [muestras] [escala%]   ->  E.png y E.json (esquinas de la pantalla)"""
import bpy, sys, math, json, os
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as w2c
SAL = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 24; ESC = int(sys.argv[3]) if len(sys.argv) > 3 else 40
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection
def mat(n, c, r=.5, m=0., em=0., g=0, gf=.2):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
    if g: x = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = g; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = gf; bu.inputs['Distance'].default_value = .002; t.links.new(x.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal'])
    return M
def caja(d, p, M, bev=.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=rot); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(location=False, rotation=False); o.data.materials.append(M)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(d) * .45); b.segments = 4
    bpy.ops.object.shade_smooth(); return o
def torno(perf, p, M, k=64):
    me = bpy.data.meshes.new('t'); me.from_pydata([(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), z) for r, z in perf for i in range(k)], [], [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(perf) - 1) for i in range(k)]); o = bpy.data.objects.new('t', me); COL.objects.link(o); o.location = p; me.materials.append(M); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); x = o.modifiers.new('b', 'BEVEL'); x.width = .0015; x.segments = 2; return o
neg = mat('neg', (.018, .019, .021), .45, g=300, gf=.15); mesa = mat('mesa', (.52, .36, .22), .45, g=9); bla = mat('bla', (.82, .81, .78), .5)
caja((2.4, .9, .04), (0, 0, -.02), mesa, .004); MW, MH = .56, .60  # monitor
Z = .145; caja((MW + .022, .028, MH + .024), (0, .10, Z + MH / 2), neg, .006); pan = caja((MW, .004, MH), (0, .0845, Z + MH / 2), mat('pan', (.004, .004, .005), .16), .0008); caja((.09, .02, .20), (0, .125, .10), mat('pie', (.35, .35, .36), .35, 1.), .004); caja((.26, .19, .010), (0, .12, .006), mat('pie2', (.35, .35, .36), .35, 1.), .004)
caja((.44, .135, .016), (-.02, -.19, .010), bla, .006)  # teclado
tec = mat('tecla', (.70, .70, .69), .55)
for f in range(5):
    for c in range(15): caja((.0245, .0205, .008), (-.02 - .203 + c * .029, -.142 - f * .0245, .021), tec, .0022)
taza = mat('loza', (.80, .55, .10), .25); torno([(0, .004), (.034, .004), (.038, .010), (.041, .092), (.0385, .092), (.036, .012), (0, .010)], (.235, -.10, 0), taza); torno([(0, .080), (.0375, .080)], (.235, -.10, 0), mat('cafe', (.05, .02, .008), .08))
c = bpy.data.curves.new('a', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0052; s = c.splines.new('NURBS'); s.points.add(6); s.use_endpoint_u = True
for q, a in zip(s.points, range(7)): t = -math.pi / 2 + math.pi * a / 6; q.co = (.040 + .030 * math.cos(t), 0, .050 + .029 * math.sin(t), 1)
o = bpy.data.objects.new('a', c); COL.objects.link(o); o.location = (.235, -.10, 0); o.rotation_euler = (0, 0, -.5); c.materials.append(taza)
caja((6, .1, 4), (0, 2.6, 1.5), mat('muro', (.80, .77, .70), .9), 0); caja((1.5, .02, 1.9), (.75, 2.53, 1.35), mat('ven', (.85, .93, 1.), .5, em=4.5), 0); [caja((.05, .04, 1.9), (x, 2.5, 1.35), bla, 0) for x in (.0, .75, 1.5)]
hoja = mat('hoja', (.07, .20, .06), .5)
import random; random.seed(4)
torno([(0, 0), (.10, 0), (.13, .24), (.12, .24), (0, .22)], (-.62, 1.5, .1), mat('mac', (.55, .25, .14), .8))
for i in range(34): a = random.uniform(0, 6.28); l = random.uniform(.25, .6); caja((.09, .006, l), (-.62 + .22 * math.cos(a) * random.random(), 1.5 + .2 * math.sin(a), .38 + l * .45), hoja, .002, (random.uniform(-.5, .5), random.uniform(-.7, .7), a))
def area(p, a, e, c, tam): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.size = tam; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = p; o.rotation_euler = (V(a) - V(p)).to_track_quat('-Z', 'Y').to_euler()
area((1.7, .1, 1.3), (0, 0, .2), 26, (1, .95, .86), .9); area((-1.6, -1.2, 1.7), (0, 0, .2), 16, (.86, .93, 1), 1.4)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.8, .85, .9, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .45
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); COL.objects.link(co); S.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; vf = 36; cd.lens = 12 / math.tan(math.radians(vf) / 2); p = V((-.075, -1.34, .50)); a = V((-.012, .08, .395)); co.location = p; co.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = (V((0, .083, .45)) - p).length; cd.dof.aperture_fstop = 2.2
S.render.engine = 'CYCLES'; S.cycles.samples = N; S.cycles.use_denoising = True; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .05; S.render.threads_mode = 'FIXED'; S.render.threads = 2; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, ESC; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'PNG'
bpy.context.view_layer.update(); q = []
for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): c = w2c(S, co, V((sx * MW / 2, .0822, Z + MH / 2 + sz * MH / 2))); q.append([round(c.x * 1080, 2), round((1 - c.y) * 1920, 2)])
json.dump(dict(pantalla=q), open(SAL + '/E.json', 'w')); print(q); S.render.filepath = SAL + '/E.png'; bpy.ops.render.render(write_still=True); print('LISTO E')
