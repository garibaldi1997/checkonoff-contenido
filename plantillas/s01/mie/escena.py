"""Mesa con hule, tres vasos de peltre, llave y reloj de arena. python escena.py <trabajo> [esc%] [muestras] [parte/total] [segundos sueltos...]
Dibuja solo los cuadros distintos (los quietos se reutilizan) en <trabajo>/c<esc>/fNNNNN.jpg y deja homografia.json."""
import bpy, sys, math, json, os, pathlib, zlib
from mathutils import Vector as V, Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
A = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(A)); O = pathlib.Path(sys.argv[1]); ESC = int(sys.argv[2]) if len(sys.argv) > 2 else 100; N = int(sys.argv[3]) if len(sys.argv) > 3 else 24
PT, TOT = map(int, (sys.argv[4] if len(sys.argv) > 4 else '0/1').split('/')); SUEL = [float(x) for x in sys.argv[5:]]
import guion as G
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection
def lin(h): return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
def mat(n, c=(1, 1, 1), r=.4, m=0, img=None, coat=0, esc=None, bump=None):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    if img:
        ti = t.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(A / 'tex' / img), check_existing=True); t.links.new(ti.outputs[0], b.inputs['Base Color'])
        if esc: tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (esc, esc, 1); mp.inputs['Location'].default_value = (.36, .12, 0); t.links.new(tc.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], ti.inputs[0])
    if bump:
        tc = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = bump[0]; no.inputs['Detail'].default_value = 3; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump[1]; bu.inputs['Distance'].default_value = .02; t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal'])
        if coat: t.links.new(bu.outputs[0], b.inputs['Coat Normal'])
    return M
def vacio(par=None):
    o = bpy.data.objects.new('v', None); COL.objects.link(o); o.parent = par; return o
def revol(n, perf, M, par, K=128, uv=None):
    """superficie de revolucion con uv (vuelta, altura)"""
    v = [(r * math.cos(2 * math.pi * k / K), r * math.sin(2 * math.pi * k / K), z) for r, z in perf for k in range(K)]; q = len(perf)
    fc = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(q - 1) for k in range(K)]
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], fc); L = me.uv_layers.new(); zs = [z for _, z in perf]; z0, z1 = min(zs), max(zs)
    for f in me.polygons:
        f.use_smooth = True; i, k = divmod(f.index, K)
        for l, (a, b) in zip(f.loop_indices, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))): L.data[l].uv = (b / K, uv(*perf[a]) if uv else (perf[a][1] - z0) / (z1 - z0 + 1e-9))
    o = bpy.data.objects.new(n, me); COL.objects.link(o); me.materials.append(M); o.parent = par; return o
def tubo(n, pts, r, M, par, cyc=False):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc; s.use_smooth = True
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    o = bpy.data.objects.new(n, c); COL.objects.link(o); c.materials.append(M); o.parent = par; return o
# --- hule
bpy.ops.mesh.primitive_plane_add(size=60); me = bpy.context.object; me.data.materials.append(mat('hule', r=.42, img='hule.png', coat=.35, esc=1 / 4.3, bump=(1.1, .35)))
# --- vasos boca abajo: z=0 es la boca, arriba la base
orilla = mat('orilla', lin('17233F'), .2, coat=1); VAS = {}
def vaso(c, col):
    v = vacio(); H, Rb, Rt = G.ALTO, G.R - .035, .665
    pared = mat(c, r=.2, img=f'{c}.png', coat=1, bump=None); tapa = mat(c + 't', r=.2, img=f'{c}_t.png', coat=1, bump=None); den = mat(c + 'd', lin('F4F0E6'), .22, coat=1, bump=None); liso = mat(c + 'l', lin(col), .2, coat=1)
    r = lambda z: Rb + (Rt - Rb) * (z / H) + .035 * math.sin(math.pi * z / H)
    revol('pared', [(r(z), z) for z in [H * .94 * k / 24 for k in range(25)]], pared, v, uv=lambda q, z: z / H)
    ho = [(r(H * .94), H * .94), (Rt - .008, H * .972), (Rt - .035, H * .993), (Rt - .075, H), (Rt - .11, H - .008), (Rt - .135, H - .035), (Rt - .17, H - .042)]; revol('hombro', ho, liso, v)
    K = 96; q = Rt - .17; m = bpy.data.meshes.new('tapa'); m.from_pydata([(q * math.cos(2 * math.pi * k / K), q * math.sin(2 * math.pi * k / K), H - .042) for k in range(K)], [], [tuple(range(K))]); L = m.uv_layers.new()
    for i, l in enumerate(m.polygons[0].loop_indices): a = 2 * math.pi * i / K; L.data[l].uv = (.5 + .5 * math.cos(a), .5 + .5 * math.sin(a))
    o = bpy.data.objects.new('tapa', m); COL.objects.link(o); m.materials.append(tapa); o.parent = v
    revol('dentro', [(r(z) - .03, z) for z in [H * .95 * k / 12 for k in range(13)]] + [(.001, H * .95)], den, v)
    tubo('boca', [((Rb + .0) * math.cos(a), (Rb + .0) * math.sin(a), .035) for a in [2 * math.pi * k / 128 for k in range(128)]], .036, orilla, v, True)
    P = []  # asa de cinta redondeada
    for k in range(33):
        a = -math.pi / 2 + math.pi * k / 32; zc, hz = H * .5, H * .29; z = zc + hz * math.sin(a); P.append((r(zc + hz * math.sin(a)) - .02 + .42 * math.cos(a) ** .75, 0, z))
    o = tubo('asa', P, .062, liso, v); o.rotation_euler[2] = G.ASA; o.scale = (1, 1.35, 1); VAS[c] = v
vaso('rojo', 'D8121C'); vaso('azul', '1450C8'); vaso('amarillo', 'FFC400')
# --- llave con etiqueta
lv = vacio(); lat = mat('laton', lin('E8B84A'), .24, 1, bump=(9, .12)); cuv = bpy.data.curves.new('ll', 'CURVE'); cuv.dimensions = '2D'; cuv.fill_mode = 'BOTH'; cuv.extrude = .028; cuv.bevel_depth = .014; cuv.bevel_resolution = 3
def contorno(p):
    s = cuv.splines.new('POLY'); s.points.add(len(p) - 1); s.use_cyclic_u = True
    for q, a in zip(s.points, p): q.co = (*a, 0, 1)
cx, rr = -.40, .245; a0 = math.asin(.075 / rr)
con = [(cx + rr * math.cos(a), rr * math.sin(a)) for a in [a0 + (2 * math.pi - 2 * a0) * k / 60 for k in range(61)]]
con += [(.60, -.075), (.60, -.15), (.545, -.215), (.50, -.15), (.455, -.15), (.41, -.235), (.355, -.235), (.33, -.15), (.29, -.15), (.255, -.20), (.215, -.20), (.19, -.075)][::1]
con = con[:61] + [(.19, -.075), (.215, -.20), (.255, -.20), (.29, -.13), (.33, -.13), (.355, -.235), (.41, -.235), (.45, -.13), (.495, -.13), (.525, -.205), (.575, -.205), (.62, -.12), (.66, -.01), (.60, .075)]
contorno(con); contorno([(cx - .06 + .088 * math.cos(-a), .088 * math.sin(-a)) for a in [2 * math.pi * k / 40 for k in range(40)]])
o = bpy.data.objects.new('llave', cuv); COL.objects.link(o); cuv.materials.append(lat); o.parent = lv; o.location = (0, .30, .045)
# etiqueta: gira sobre su eje largo para enseñar el reverso
et = vacio(lv); EW, EH = .98, .572; ET = (.06, -.21, .035)
def cara(nom, z, inv):
    bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.scale = (EW * .985, EH * .985, 1); p.location = (0, 0, z); p.parent = et
    if inv: p.rotation_euler = (math.pi, 0, 0)
    p.data.materials.append(mat(nom, r=.6, img=nom + '.png'))
bpy.ops.mesh.primitive_cube_add(size=1); q = bpy.context.object; q.scale = (EW, EH, .02); bpy.ops.object.transform_apply(scale=True); q.parent = et; q.data.materials.append(mat('carton', lin('E0127C'), .6)); b = q.modifiers.new('b', 'BEVEL'); b.width = .006
cara('frente', .0112, 0); cara('atras', -.0112, 1)
aro = [(cx - .06 + .115 * math.cos(a), .16 + .135 * math.sin(a), .062 + .03 * math.sin(a * 1.0)) for a in [2 * math.pi * k / 48 for k in range(48)]]; tubo('aro', aro, .014, mat('acero', (.75, .75, .75), .2, 1), lv, True)
# --- reloj de arena
rl = vacio(); rl.rotation_euler[0] = -.62; mad = mat('madera', lin('E0127C'), .35, coat=.6); RH = 1.5; RR = .40; rl.scale = (.92,) * 3
for z in (.05, RH - .05): revol('t', [(.001, z - .05), (.50, z - .05), (.53, z - .025), (.53, z + .025), (.50, z + .05), (.001, z + .05)], mad, rl, 64)
for k in range(3): a = .6 + k * 2.094; tubo('col', [(.46 * math.cos(a), .46 * math.sin(a), .08), (.46 * math.cos(a), .46 * math.sin(a), RH - .08)], .035, mat('laton2', lin('E8B84A'), .25, 1), rl)
VI = bpy.data.materials.new('vidrio'); VI.use_nodes = True; t = VI.node_tree; t.nodes.clear(); ou = t.nodes.new('ShaderNodeOutputMaterial'); mx = t.nodes.new('ShaderNodeMixShader'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); gl = t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .04; lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .22; tr.inputs[0].default_value = (.93, .98, .97, 1)
t.links.new(lw.outputs['Facing'], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], ou.inputs[0])
zm = RH / 2; bulbo = lambda z: .022 + RR * math.sin(math.pi * min(1, abs(z - zm) / (zm - .1)) ** .72 * .62) ** 1.0 / math.sin(math.pi * .62) * (1 if abs(z - zm) < zm - .1 else 1) if abs(z - zm) > .012 else .022
bulbo = lambda z: .024 + (RR - .024) * math.sin(math.pi / 2 * min(1, abs(z - zm) / .44)) ** 1.25
revol('vidrio', [(bulbo(z), z) for z in [.1 + (RH - .2) * k / 48 for k in range(49)]], VI, rl, 64)
arena = mat('arena', lin('FFD21F'), .85); K = 48; NZ = 14
def arena_obj(n): return revol(n, [(.01, k * .01) for k in range(NZ + 4)], arena, rl, K)
AR, AB = arena_obj('arr'), arena_obj('aba'); AR.data.materials[0] = arena
def pon_arena(p):
    """arriba baja con hoyo al centro, abajo crece el monton"""
    def fija(o, pf):
        for i, (r, z) in enumerate(pf):
            for k in range(K): a = 2 * math.pi * k / K; o.data.vertices[i * K + k].co = (r * math.cos(a), r * math.sin(a), z)
        o.data.update()
    h = .47 * (1 - p) ** .6 + .004; f = [(max(.001, bulbo(zm + h * k / NZ) - .014), zm + h * k / NZ) for k in range(NZ + 1)]; rt, zt = f[-1]; fija(AR, f + [(rt * .6, zt - .03 * rt), (rt * .25, zt - .16 * rt), (.001, zt - .22 * rt)])
    h = .40 * p ** .6 + .004; f = [(max(.001, bulbo(.105 + h * k / NZ) - .014), .105 + h * k / NZ) for k in range(NZ + 1)]; rt, zt = f[-1]; fija(AB, f + [(rt * .6, zt + .16 * rt), (rt * .2, zt + .3 * rt), (.001, zt + .33 * rt)])
ch = tubo('chorro', [(0, 0, .13), (0, 0, zm + .05)], .017, arena, rl)
# --- luz: sol de puesto con lona blanca que se refleja en el esmalte
def area(p, a, e, c, sx, sy):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = c; l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = p; o.rotation_euler = (V(a) - V(p)).to_track_quat('-Z', 'Y').to_euler()
s = bpy.data.lights.new('sol', 'SUN'); s.energy = 2.7; s.angle = .07; s.color = (1, .95, .86); o = bpy.data.objects.new('sol', s); COL.objects.link(o); o.rotation_euler = (V((0, 0, 0)) - V((-3.4, 3.2, 7))).to_track_quat('-Z', 'Y').to_euler()
area((-5, 5.5, 8), (0, 0, 0), 260, (1, 1, 1), 5, 3); area((6, -3, 8), (0, 0, 0), 190, (.9, .96, 1), 4, 6)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.92, .96, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .62
# --- camaras
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); COL.objects.link(co); S.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
CAMS = {'mesa': ((0, .52, 0), 60, 24.0, 30), 'cerca': ((.0, -.03, .05), 74, 6.9, 24)}
def camara(k):
    m, el, dist, fv = CAMS[k]; m = V(m); e = math.radians(el); co.location = m + V((0, -math.cos(e), math.sin(e))) * dist; co.rotation_euler = (m - co.location).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 12 / math.tan(math.radians(fv) / 2)
R_ = S.render; S.render.engine = 'CYCLES'; S.cycles.samples = N; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.use_denoising = True; S.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 1; S.cycles.glossy_bounces = 2; S.cycles.transparent_max_bounces = 8; S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False; S.cycles.sample_clamp_indirect = 4; S.cycles.seed = 3
R_.threads_mode = 'FIXED'; R_.threads = int(os.environ.get('HILOS', 1)); R_.use_persistent_data = True; R_.resolution_x, R_.resolution_y, R_.resolution_percentage = 1080, 1920, ESC; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = -.42
R_.image_settings.file_format = 'JPEG'; R_.image_settings.quality = 96
def estado(t):
    d = {c: G.vaso(c, t) for c in VAS}
    if G.TOMA(t) == 'cerca':  # se retiran los tres; el rojo es el ultimo en salir
        u = G.sm((t - G.CIERRE) / .62); d = {'azul': (9, 0, 0, 0), 'amarillo': (-9, 0, 0, 0), 'rojo': (0 + 1.9 * u, .9 + 3.4 * u, 1.2 * (1 - .3 * u), .5)}
    return d, G.llave(t), G.reloj(t), G.TOMA(t)
def pose(e):
    d, (x, y, r, v), q, cam = e; camara(cam)
    for c, (a, b, z, i) in d.items(): VAS[c].location = (a, b, z); VAS[c].rotation_euler = (-i, 0, 0)
    lv.location = (x, y, 0); lv.rotation_euler = (0, 0, r); al = math.sin(math.pi * v); et.location = (ET[0], ET[1] - .02 * al, ET[2] + .42 * al); et.rotation_euler = (math.pi * v, 0, 0)
    for o in [rl] + list(rl.children): o.hide_render = q is None
    if q: rl.location = (0, q[0] + .35, .28); pon_arena(q[1]); ch.hide_render = not .0 < q[1] < .985
def animar(e0, e1):
    """dos llaves alrededor del cuadro: barrido real de lo que se mueve"""
    for f, e in ((0, e0), (2, e1)):
        d, (x, y, r, v), *_ = e
        for c, (a, b, z, i) in d.items(): VAS[c].location = (a, b, z); VAS[c].rotation_euler = (-i, 0, 0); VAS[c].keyframe_insert('location', frame=f); VAS[c].keyframe_insert('rotation_euler', frame=f)
        lv.location = (x, y, 0); lv.rotation_euler = (0, 0, r); lv.keyframe_insert('location', frame=f); lv.keyframe_insert('rotation_euler', frame=f)
    S.frame_set(1)
def limpia():
    for o in list(VAS.values()) + [lv]: o.animation_data_clear()
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
def caja_px(o):
    """rectangulo en pixeles que ocupa un objeto y su sombra"""
    k, p = o; P = []
    if k == 'llave': P = [(p[0] + a, p[1] + b, z) for a in (-.85, .85) for b in (-.75, .75) for z in (0, .8)]
    elif k == 'reloj': P = [(a, p[0] + b, z) for a in (-.65, .65) for b in (-.4, 1.6) for z in (0, 1.6)]
    else: P = [(p[0] + a, p[1] + b, max(0, p[2] + z)) for a in (-1.05, 1.5) for b in (-1.05, 1.25) for z in (-.3, 1.6)]
    P += [(x + .486 * z, y - .457 * z, 0) for x, y, z in P]; q = [w2c(S, co, V(a)) for a in P]; return min(a.x for a in q), min(a.y for a in q), max(a.x for a in q), max(a.y for a in q)
def partes(e): return {**{c: tuple(round(z, 4) for z in p) for c, p in e[0].items()}, 'llave': tuple(round(z, 4) for z in e[1]), 'reloj': e[2] and tuple(round(z, 3) for z in e[2])}
def zona(a, b):
    p, q = partes(a), partes(b); B = [caja_px((k, z)) for k in p if p[k] != q[k] for z in (p[k], q[k]) if z]
    if not B: return None
    B = [(max(0, b[0] - .02), max(0, b[1] - .012), min(1, b[2] + .02), min(1, b[3] + .012)) for b in B]; B = [b for b in B if b[2] - b[0] > .03 and b[3] - b[1] > .03]
    return (min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)) if B else None
camara('mesa'); bpy.context.view_layer.update(); H = {}
for k in CAMS:
    camara(k); bpy.context.view_layer.update(); H[k] = [[round(c.x * 1080, 3), round((1 - c.y) * 1920, 3)] for c in [w2c(S, co, V(p)) for p in ((-3, 3, 0), (3, 3, 0), (3, -3, 0), (-3, -3, 0))]]
if PT == 0: json.dump(H, open(O / 'homografia.json', 'w'))
fr = O / (f'p{ESC}' if SUEL else f'c{ESC}'); fr.mkdir(exist_ok=True); red = lambda e: json.dumps(e, default=float) if 0 else repr([[round(float(z), 4) for z in w] for w in e[0].values()]) + repr([round(float(z), 4) for z in e[1]]) + repr(e[2] and [round(float(z), 3) for z in e[2]]) + e[3]
T = SUEL or [i / 30 for i in range(int(round(G.DUR * 30)))]; vis, mapa, pend = {}, [], []
for i, t in enumerate(T):
    e = estado(t); h = red(e)
    if h not in vis: vis[h] = i; pend.append((i, e))
    mapa.append(vis[h])
if PT == 0 and not SUEL: json.dump(mapa, open(fr / 'mapa.json', 'w')); print('distintos', len(pend), 'de', len(T), flush=True)
import time, cv2, numpy as np
RW, RHH = 1080 * ESC // 100, 1920 * ESC // 100
def dibuja(f, e, n, z=None, mov=None):
    pose(e); limpia(); pose(e); bpy.context.view_layer.update(); R_.use_motion_blur = bool(mov); R_.motion_blur_shutter = .55; S.cycles.samples = n
    if mov: animar(*mov)
    R_.use_border = z is not None; R_.use_crop_to_border = z is not None
    if z: R_.border_min_x, R_.border_min_y, R_.border_max_x, R_.border_max_y = z
    R_.filepath = str(f); bpy.ops.render.render(write_still=True)
if SUEL:
    for i, e in pend: z = time.time(); dibuja(fr / f'f{i:05d}.jpg', e, N); print(i, round(time.time() - z, 1), flush=True)
    sys.exit()
# placas completas: reposos entre acciones. Los demas cuadros solo vuelven a dibujar la zona que cambia
pl = fr / 'placas'; pl.mkdir(exist_ok=True); tp = [G.b0 + .5, G.k1 - .02, G.k1 + G.D1 + .02, G.k2 - .02, G.k2 + G.D2 + .02, G.k2 + G.D2 + .8, G.k3 - .02, G.k3 + G.D3 + .02] + [a + d + .03 for a, d, *_ in G.CAM] + [G.RA + .02, G.REVE + .75, G.CIERRE + .02, G.CIERRE + .9, G.VOLTEA + .9]
PL = [(pl / f'{k:02d}.png', estado(round(t * 30) / 30)) for k, t in enumerate(tp)]
TR = [tuple(map(float, x.split('-'))) for x in os.environ.get('TRAMOS', '').split(',') if x]  # TRAMOS=22.9-27.1,29.6-33 dibuja solo eso
if TR: us = {mapa[i] for i, t in enumerate(T) if any(a <= t <= b for a, b in TR)}; pend = [p for p in pend if p[0] in us]; PL = [PL[k] for k in (-4, -1)]
if True:
    R_.image_settings.file_format = 'PNG'
    for f, e in PL[PT::TOT]:
        if not f.exists(): z = time.time(); g = f.with_suffix('.tmp.png'); dibuja(g, e, N * 2); g.rename(f); print('placa', f.name, round(time.time() - z, 1), flush=True)
while not all(f.exists() for f, _ in PL): time.sleep(3)
R_.image_settings.file_format = 'PNG'; IM = [cv2.imread(str(f)) for f, _ in PL]; tmp = fr / f'zona{PT}.png'
for i, e in pend[PT::TOT]:
    f = fr / f'f{i:05d}.jpg'
    if f.exists(): continue
    t = i / 30; z0 = time.time(); camara(e[3]); bpy.context.view_layer.update(); C = []
    for k, (_, p) in enumerate(PL):
        if p[3] == e[3]: z = zona(p, e); C.append(((z[2] - z[0]) * (z[3] - z[1]) if z else 0, k, z))
    ar, k, z = min(C, key=lambda c: c[0]); im = IM[k].copy()
    if z:
        x0, y0, x1, y1 = round(z[0] * RW), round(z[1] * RHH), round(z[2] * RW), round(z[3] * RHH); z = (x0 / RW, y0 / RHH, x1 / RW, y1 / RHH); a, b = estado(max(0, t - 1 / 30)), estado(t + 1 / 30)
        mov = (a, b) if a[3] == b[3] == e[3] and partes(a) != partes(b) else None
        dibuja(tmp, e, N, z, mov); q = cv2.imread(str(tmp)); Y0 = max(0, RHH - y0 - q.shape[0]); q = q[:RHH - Y0, :RW - x0]; h, w = q.shape[:2]; bo = max(3, 14 * ESC // 100)
        m = np.minimum(np.minimum(np.arange(w) + (1e3 if x0 == 0 else 0), (w - 1 - np.arange(w)) + (1e3 if x0 + w >= RW else 0))[None], np.minimum(np.arange(h) + (1e3 if Y0 <= 0 else 0), (h - 1 - np.arange(h)) + (1e3 if Y0 + h >= RHH else 0))[:, None]); m = np.clip(m / bo, 0, 1)[..., None]
        s_ = im[Y0:Y0 + h, x0:x0 + w]; im[Y0:Y0 + h, x0:x0 + w] = np.clip(s_ * (1 - m) + q * m + .5, 0, 255).astype(np.uint8)
    cv2.imwrite(str(f), im, [cv2.IMWRITE_JPEG_QUALITY, 96]); print(i, f'{ar:.2f}', round(time.time() - z0, 1), flush=True)
