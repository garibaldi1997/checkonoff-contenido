"""La esquina de la oficina la noche de Reyes. Blender (bpy). 1 unidad = 10 cm.
python escena.py <salida> <toma M|K|W|F|C> <estado a|d> <pase S|A|T|P|G> [muestras] [escala%] [oculta,...] [dir N|D]
estado a = noche del 5 (carta, agua llena, pasto entero) · d = amanecer del 6 (ticket, agua a medias, pasto mordido)
pases: S sol/luna directo SIN ventana (la ventana y las sombras de los Reyes las pinta reel.py) · A cielo · T celular · P posicion · G quien es quien"""
import bpy, sys, math, random, os, numpy as np
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bota
sal, toma, est, pase = sys.argv[1:5]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 64; ESC = int(sys.argv[6]) if len(sys.argv) > 6 else 100
oculta = [x for x in (sys.argv[7] if len(sys.argv) > 7 else '').split(',') if x]; suf = sys.argv[8] if len(sys.argv) > 8 else ''
random.seed(6); rng = np.random.default_rng(6)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; ID = {}
Z0 = 7.5
def mat(n, c, r=.6, m=0, grano=0, gf=.15, var=0, em=0, img=None, trans=0, dist=.01, esc2=3):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    tc = t.nodes.new('ShaderNodeTexCoord')
    if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
    if grano: no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = grano; no.inputs['Detail'].default_value = 5; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = gf; bu.inputs['Distance'].default_value = dist; t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal'])
    if var:
        no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = esc2; no.inputs['Detail'].default_value = 8; no.inputs['Roughness'].default_value = .65; ra = t.nodes.new('ShaderNodeValToRGB'); e = ra.color_ramp.elements; e[0].position = .3; e[1].position = .72; e[0].color = (*[x * (1 - var) for x in c], 1); e[1].color = (*[min(1, x * (1 + var)) for x in c], 1); t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], ra.inputs[0]); t.links.new(ra.outputs[0], b.inputs['Base Color'])
    if img: ti = t.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(img); t.links.new(ti.outputs[0], b.inputs['Base Color'])
    if trans:  # vidrio y agua que dejan pasar la luz directa
        tr = t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*c, 1); gl = t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .05; fr = t.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .05; mx = t.nodes.new('ShaderNodeMixShader'); o = t.nodes['Material Output']; df = t.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (*c, 1); m2 = t.nodes.new('ShaderNodeMixShader'); m2.inputs[0].default_value = trans; t.links.new(tr.outputs[0], m2.inputs[1]); t.links.new(df.outputs[0], m2.inputs[2]); t.links.new(fr.outputs['Fresnel'], mx.inputs[0]); t.links.new(m2.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
    return M
def pon(o, M=None, idn=None, par=None):
    if M: o.data.materials.append(M)
    if idn: ID.setdefault(idn, []).append(o)
    if par: o.parent = par
    return o
def caja(d, p, M, bev=.03, rot=(0, 0, 0), par=None, seg=4, idn=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(scale=True); o.location = p; o.rotation_euler = rot
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = min(bev, min(d) * .49); x.segments = seg; x.limit_method = 'NONE'
    for f in o.data.polygons: f.use_smooth = True
    return pon(o, M, idn, par)
def cil(r, h, p, M, rot=(0, 0, 0), par=None, bev=.01, v=64, r2=None, idn=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, vertices=v); o = bpy.context.object; o.location = p; o.rotation_euler = rot
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 3
    pon(o, M, idn, par); bpy.ops.object.shade_auto_smooth(angle=.7); return o
def curva(pts, r, M, par=None, idn=None, rad=None):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for i, (q, p) in enumerate(zip(s.points, pts)): q.co = (*p, 1); q.radius = 1 if rad is None else rad[i]
    s.use_smooth = True; o = bpy.data.objects.new('c', c); COL.objects.link(o); return pon(o, M, idn, par)
def vacio(p, rot=(0, 0, 0), par=None): o = bpy.data.objects.new('v', None); COL.objects.link(o); o.location = p; o.rotation_euler = rot; o.parent = par; return o
def torno(perf, M, par=None, K=180, idn=None):
    me = bpy.data.meshes.new('t'); me.from_pydata([(r * math.cos(2 * math.pi * k / K), r * math.sin(2 * math.pi * k / K), z) for r, z in perf for k in range(K)], [], [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(len(perf) - 1) for k in range(K)]); o = bpy.data.objects.new('t', me); COL.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    return pon(o, M, idn, par)
def hoja(w, h, M, par, idn, comba=.05, alto=24):  # papel con un poco de curva, de pie, cara a -y
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=alto, size=1); o = bpy.context.object
    for v in o.data.vertices: x, y = v.co.x, v.co.y; v.co = (x * w, comba * (1 - (2 * x) ** 2) * -1 + .06 * max(0, y) ** 2 * h, (y + .5) * h)
    for f in o.data.polygons: f.use_smooth = True
    x = o.modifiers.new('s', 'SOLIDIFY'); x.thickness = .012; return pon(o, M, idn, par)
AQ = os.path.dirname(os.path.abspath(__file__))
# --- cuarto
muro = mat('muro', (.74, .70, .64), .9, grano=9, gf=.10, var=.035, esc2=.5); mue = mat('mueble', (.055, .20, .215), .42, grano=60, gf=.03, var=.06, esc2=1.2); cub = mat('cubierta', (.80, .78, .73), .38, grano=50, gf=.03, var=.03); piso = mat('piso', (.42, .36, .32), .5, var=.1); bl = mat('blanco', (.80, .80, .76), .5)
XI = -6.6
pon(caja((40, .4, 40), (10, .2, 16), muro, 0), idn='muro')
izq = caja((.4, 40, 40), (XI - .2, -18, 16), muro, 0); caja((40, 40, .4), (10, -20, -.2), piso, 0); caja((40, 40, .4), (10, -20, 32.2), muro, 0)
caja((17.5, 4.7, .28), (2.2, -2.36, Z0 - .14), cub, .05, idn='mesa'); caja((17.2, 4.4, 6.4), (2.2, -2.25, Z0 - .28 - 3.2), mue, .03); caja((17, 4, .8), (2.2, -2.1, .4), mat('zoclo', (.03, .08, .09), .6), .02)
for i in range(4): caja((4.16, .12, 6.0), (-4.2 + i * 4.27, -4.5, Z0 - .45 - 3.0), mue, .04); cil(.05, 1.3, (-2.5 + i * 4.27 if i % 2 == 0 else -5.9 + i * 4.27, -4.66, Z0 - 1.6), mat('jal', (.75, .6, .35), .3, 1), rot=(0, 0, 0))
ven = mat('cielo', (1, 1, 1), 1, em=1)
WY, WZ, WW, WH = -5.6, 15.4, 6.4, 11.5  # ventana en la pared izquierda
o = caja((.05, WW, WH), (XI + .03, WY, WZ), ven, 0, idn='cielo')
for y in (-WW / 2, 0, WW / 2): caja((.34, .26, WH + .3), (XI + .1, WY + y, WZ), bl, .03, idn='marco')
for z in (-WH / 2, -WH / 6, WH / 6, WH / 2): caja((.30, WW + .3, .24), (XI + .1, WY, WZ + z), bl, .03, idn='marco')
caja((.9, WW + 1, .2), (XI + .4, WY, WZ - WH / 2 - .2), bl, .04)
# --- carpetas y reloj (toma abierta)
cols = [(.62, .16, .10), (.78, .52, .10), (.30, .14, .34), (.10, .34, .36), (.75, .70, .60)]
if toma == 'W':
    for i in range(7): c = cols[(i * 2) % 5]; w = .62; x = 5.4 + i * .66; m = mat('arch', c, .55, grano=80, gf=.05); q = vacio((x, -1.6, Z0)); q.rotation_euler = (0, .13 if i == 0 else 0, 0); q.location.x -= .32 if i == 0 else 0; caja((w, 2.6, 3.1), (0, 0, 1.56), m, .03, par=q); caja((w * .7, .02, 1.3), (0, -1.31, 1.9), bl, .005, par=q); cil(.12, .03, (0, -1.31, .6), mat('aro', (.7, .7, .7), .3, 1), rot=(math.pi / 2, 0, 0), par=q)
    RX, RZ = 6.1, 18.3; rl = vacio((RX, -.02, RZ)); cil(1.42, .3, (0, -.15, 0), mat('aro', (.62, .16, .10), .4), rot=(math.pi / 2, 0, 0), par=rl, bev=.06); cil(1.24, .02, (0, -.31, 0), bl, rot=(math.pi / 2, 0, 0), par=rl, bev=0); ng = mat('ng', (.03, .05, .06), .6)
    for k in range(12): a = k * math.pi / 6; caja((.07 if k % 3 else .11, .02, .2), (1.05 * math.sin(a), -.33, 1.05 * math.cos(a)), ng, 0, rot=(0, a, 0), par=rl)
    for L, w, a in ((.62, .13, (3 + 7 / 60) * math.pi / 6), (.95, .09, 7 * math.pi / 30)): caja((w, .03, L), (L * .42 * math.sin(a), -.36, L * .42 * math.cos(a)), ng, .01, rot=(0, a, 0), par=rl)
    cil(.09, .06, (0, -.37, 0), ng, rot=(math.pi / 2, 0, 0), par=rl)
# --- bota
bt = vacio((.15, -2.05, Z0), (0, 0, math.radians(-38)))
Vb, Fb, zo, sup = bota.malla(.0135 if toma != 'W' else .024)
me = bpy.data.meshes.new('bota'); me.from_pydata(Vb.tolist(), [], Fb.tolist()); o = bpy.data.objects.new('bota', me); COL.objects.link(o)
miel = (.52, .27, .085)
for m in (mat('piel', miel, .62, grano=26, gf=.22, var=.24, dist=.02, esc2=2.6), mat('piel2', (.45, .22, .065), .55, grano=26, gf=.22, var=.25, dist=.02, esc2=3), mat('cuello', (.17, .10, .06), .8, grano=40, gf=.3, var=.15), mat('suela', (.055, .05, .045), .75, grano=60, gf=.2, var=.2), mat('vira', (.62, .46, .26), .7, grano=40, gf=.2, var=.15), mat('forro', (.10, .07, .05), .95)): me.materials.append(m)
for n, v in bota.CAMPOS.items(): me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', v.astype(np.float32))
uno = mat('bota', miel, .62, grano=26, gf=.22, var=.24, dist=.02, esc2=2.6); t = uno.node_tree; b = t.nodes['Principled BSDF']; col = b.inputs['Base Color'].links[0].from_socket
def capa(col, fac, c):
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(fac, mx.inputs[0]); t.links.new(col, mx.inputs[6]); 
    if len(c) == 3: mx.inputs[7].default_value = (*c, 1)
    return mx.outputs[2]
def paso(s, a, e): r_ = t.nodes.new('ShaderNodeMapRange'); r_.inputs[1].default_value = a - e; r_.inputs[2].default_value = a + e; t.links.new(s, r_.inputs[0]); return r_.outputs[0]
def campo(n): a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = n; return paso(a.outputs['Fac'], 0, .12)
co_ = t.nodes.new('ShaderNodeTexCoord'); se = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(co_.outputs['Object'], se.inputs[0]); ab = t.nodes.new('ShaderNodeMath'); ab.operation = 'SUBTRACT'; ab.inputs[1].default_value = .242; t.links.new(se.outputs[2], ab.inputs[0]); a2 = t.nodes.new('ShaderNodeMath'); a2.operation = 'ABSOLUTE'; t.links.new(ab.outputs[0], a2.inputs[0]); ne = t.nodes.new('ShaderNodeMath'); ne.operation = 'SUBTRACT'; ne.inputs[0].default_value = 0; t.links.new(a2.outputs[0], ne.inputs[1])
col = capa(col, campo('piel2'), (.45, .22, .065)); col = capa(col, campo('cuello'), (.17, .10, .06)); su = campo('suela'); col = capa(col, su, (.055, .05, .045)); mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; t.links.new(su, mu.inputs[0]); t.links.new(paso(ne.outputs[0], -.022, .003), mu.inputs[1]); col = capa(col, mu.outputs[0], (.62, .46, .26)); t.links.new(col, b.inputs['Base Color'])
me.materials.append(uno); me.polygons.foreach_set('material_index', np.where(np.median(zo[Fb], 1) == 5, 5, 6).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(Fb), bool)); pon(o, None, 'bota', bt)
x = o.modifiers.new('s', 'SMOOTH'); x.factor = .5; x.iterations = 3
hilo = mat('hilo', (.80, .66, .42), .8); lat = mat('ojillo', (.75, .55, .25), .3, 1); agu = mat('agujeta', (.50, .06, .035), .85, grano=120, gf=.5)
def puntadas(P, paso=.075, r=.0085):
    P = np.array(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = lambda u: np.array([np.interp(u, s, P[:, i]) for i in range(3)])
    for u in np.arange(0, s[-1] - paso, paso): curva([q(u + paso * k * .62 / 3) for k in range(4)], r, hilo, bt, 'bota')
def en(o, r): return sup(o, r)
if toma != 'W':
    for off in (.045, .10):  # costura de la puntera
        P = []
        for a in np.linspace(-1.42, 1.42, 60): y = .52 * math.sin(a); xx = 1.11 + off; o_ = np.array([xx, 0, .42]) + 1.6 * np.array([0, math.sin(a), math.cos(a)]); p = en(o_, [0, -math.sin(a), -math.cos(a)]); zz = p[2]; p = en([1.11 + off + .10 * zz - .18 * (p[1] / .5) ** 2, *(np.array([0, .42]) + 1.6 * np.array([math.sin(a), math.cos(a)]))], [0, -math.sin(a), -math.cos(a)]); P.append(p + [0, .004 * math.sin(a), .004 * math.cos(a)])
        puntadas(P)
    P = [(x_, (-bota.ancho(x_) - .035) - .05 * bota.sm(x_, .3, 1.6), .264) for x_ in np.linspace(-.45, 1.42, 70)] + [(1.42 + .555 * math.sin(a), -.05 - .57 * math.cos(a), .264) for a in np.linspace(.05, 2.6, 50)]; puntadas(P, .085, .010)
def frente(z, lado, dy): y = lado * (dy + .03 * z); return en((2.2, y, z + .9), (-1, 0, -.42))
filas = [(1.02 + k * .235) for k in range(7)]; oj = []
for z in filas:
    f = []
    for l in (-1, 1): p = frente(z - .55, l, .245); q = frente(z - .55, l, .30); f.append(np.array(p)); n = V((.8, l * .55, .55)).normalized(); bpy.ops.mesh.primitive_torus_add(major_radius=.042, minor_radius=.014, major_segments=20, minor_segments=8); o = bpy.context.object; o.location = p + np.array(n) * .006; o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler(); pon(o, lat, 'bota', bt)
    oj.append(f)
def lazo(a, b, h, r=.034): return [tuple(a * (1 - u) + b * u + np.array([.75, 0, .65]) * h * math.sin(math.pi * u) ** .8) for u in np.linspace(0, 1, 18)]
curva(lazo(oj[0][0], oj[0][1], .06), .034, agu, bt, 'bota')
for k in range(6): curva(lazo(oj[k][0], oj[k + 1][1], .055), .034, agu, bt, 'bota'); curva(lazo(oj[k][1], oj[k + 1][0], .085), .034, agu, bt, 'bota')
def bez(P, n=40): P = np.array(P, float); m = len(P) - 1; return [tuple(sum(math.comb(m, i) * u ** i * (1 - u) ** (m - i) * P[i] for i in range(m + 1))) for u in np.linspace(0, 1, n)]
c = (oj[6][0] + oj[6][1]) / 2 + np.array([.10, 0, .02])
for l, a in ((-1, 0), (1, 1)): e = oj[6][a]; curva(lazo(e, c, .02), .034, agu, bt, 'bota'); curva(bez([c, c + [.2, l * .5, .30], c + [.35, l * .85, -.25], c + [.2, l * .45, -.45], c]), .032, agu, bt, 'bota'); curva(bez([c, c + [.2, l * .15, .12], c + [.36, l * .3, -.5], c + [.42, l * .22, -1.0 - .2 * a], c + [.62, l * .42, -1.15 - .22 * a]]), .032, agu, bt, 'bota')
cil(.075, .12, tuple(c), agu, rot=(math.pi / 2, 0, 0), par=bt, bev=.04, idn='bota')
# --- carta / ticket: en marco del cuarto, cara a la camara, metidos en la bota
boca = bt.matrix_basis @ V((-.42, 0, 0)); 
if est == 'a': cv = vacio((boca.x, boca.y, Z0 + 1.62), (math.radians(-7), math.radians(6), math.radians(-4))); hoja(1.24, 1.86, mat('sobre', (1, 1, 1), .8, img=sal + '/sobre.png'), cv, 'papel')
else: cv = vacio((boca.x, boca.y, Z0 + 1.62), (math.radians(-7), math.radians(-3), math.radians(-4))); hoja(.98, 1.95, mat('ticket', (1, 1, 1), .8, img=sal + '/ticket.png'), cv, 'papel', comba=.09)
# --- agua
vz = vacio((-1.62, -1.75, Z0)); vid = mat('vidrio', (.93, .97, .97), .02, trans=.05); torno([(0, .0), (.33, .0), (.36, .03), (.42, 1.25), (.395, 1.25), (.335, .10), (0, .09)], vid, vz, idn='vaso')
na = 1.02 if est == 'a' else .50; torno([(0, .092), (.334, .102), (.336 + .06 * (na - .1) / 1.15, na), (0, na)], mat('agua', (.62, .86, .90), .0, trans=.16), vz, idn='vaso')
# --- pasto en un plato
PX, PY = 1.70, -1.22; pl = vacio((PX, PY, Z0)); torno([(0, .30), (.47, .30), (.53, .42), (.56, .42), (.50, .20), (.36, .03), (.34, .0), (0, .0)], mat('plato', (.72, .30, .12), .3, var=.05), pl, idn='plato')
ver = [mat('p%d' % i, c, .55) for i, c in enumerate([(.16, .36, .06), (.24, .45, .08), (.33, .48, .12), (.12, .28, .06)])]
for i in range(330):
    a = rng.uniform(0, 6.28); r = .36 * math.sqrt(rng.uniform()); x, y = r * math.cos(a), r * math.sin(a); L = rng.uniform(.62, 1.05); b = rng.uniform(0, 6.28); k = rng.uniform(.04, .26); w = rng.uniform(.010, .017)
    if est == 'd': m = .26 + .52 * max(0, min(1, (x - .04) / .20)); L = min(L, m * rng.uniform(.86, 1.10)); k *= .5; 
    p = [(x + (x * .35 + k * math.cos(b)) * u ** 2 * L, y + (y * .35 + k * math.sin(b)) * u ** 2 * L, .30 + L * (u - .16 * k * u ** 3)) for u in np.linspace(0, 1, 9)]
    curva(p, w, ver[i % 4], pl, 'pasto', rad=[1, 1, 1, .95, .9, .8, .65, .42, .1] if (est == 'a' or L > .8) else [1, 1, 1, 1, .95, .9, .85, .8, .75])
# --- celular boca arriba y crayones
ce = vacio((-1.02, -3.72, Z0), (0, 0, math.radians(13))); neg = mat('cel', (.02, .025, .03), .12)
caja((.80, 1.62, .085), (0, 0, .045), mat('funda', (.62, .13, .09), .5), .04, par=ce, seg=6, idn='cel'); caja((.755, 1.575, .02), (0, 0, .084), neg, .009, par=ce, idn='cel')
bpy.ops.mesh.primitive_plane_add(size=1); pan = bpy.context.object; pan.scale = (.70, 1.50, 1); pan.location = (0, 0, .0955); pon(pan, neg, 'pantalla', ce)
for c, x, y, g in (((.62, .05, .04), .62, -3.95, .5), ((.30, .08, .42), .98, -4.02, .15), ((.80, .48, .04), 1.35, -3.72, -.35)):
    m = mat('cera', c, .5, grano=30, gf=.1); q = vacio((x, y, Z0 + .052), (0, math.pi / 2, g)); cil(.052, .66, (0, 0, 0), m, par=q, bev=.004, idn='crayon'); cil(.05, .12, (0, 0, .385), m, par=q, bev=.004, r2=.018, idn='crayon'); cil(.0535, .46, (0, 0, -.03), mat('funda', [x * .75 + .10 for x in c], .8), par=q, bev=0, idn='crayon')
# --- camaras
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); COL.objects.link(co); S.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_end = 400
pos, mira, vf, foco, fst = {'M': ((.2, -14.2, Z0 + 4.3), (.17, -1.9, Z0 + 2.5), 36.5, (.1, -2.4, Z0 + 2), 9), 'K': ((-1.42, -14.2, Z0 + 4.3), (-1.45, -1.9, Z0 + 2.5), 36.5, (-1.2, -2.4, Z0 + 2), 9), 'W': ((1.6, -33, 14.2), (1.15, 0, 13.7), 43, (0, -1, 12), 99),
  'F': ((-.72, -6.0, Z0 + 4.2), (-.80, -3.42, Z0 + .22), 40, (-1.0, -3.6, Z0 + .1), 3.2), 'C': ((.02, -8.4, Z0 + 4.05), (-.12, -1.8, Z0 + 2.66), 24.5, (boca.x, boca.y, Z0 + 2.7), 3.2)}[toma]
co.location = pos; co.rotation_euler = (V(mira) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 12 / math.tan(math.radians(vf) / 2)
cd.dof.use_dof = pase not in 'PG'; cd.dof.focus_distance = (V(foco) - V(pos)).length; cd.dof.aperture_fstop = fst / 10
# --- pases
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (0, 0, 0, 1)
S.render.engine = 'CYCLES'; C = S.cycles; C.samples = N; C.use_denoising = pase not in 'PG'; C.seed = 5; C.sample_clamp_indirect = 5; ven.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
def luz(tipo, p, a, e, tam, tam2=None):
    l = bpy.data.lights.new('l', tipo); l.energy = e; o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = p; o.rotation_euler = (V(a) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    if tipo == 'AREA': l.shape = 'RECTANGLE'; l.size = tam; l.size_y = tam2 or tam
    return o
DIR = {'N': (.74, .60, -.32), 'D': (.80, .52, -.17)}[suf[:1] or 'N']
if pase == 'S':
    o = luz('SUN', (0, 0, 0), DIR, 3.2, 0); o.data.angle = math.radians(1.1 if toma != 'C' else 2); C.max_bounces = 10; C.diffuse_bounces = 0; C.glossy_bounces = 1; C.transmission_bounces = 8; C.transparent_max_bounces = 12
    izq.visible_shadow = False; izq.visible_diffuse = False
    for q in ID['cielo'] + ID['marco']: q.visible_shadow = False
    for q in bpy.data.objects:
        if q.type == 'MESH' and q.location.x < XI + .5 and q is not izq: q.visible_shadow = False
elif pase == 'A':
    C.max_bounces = 10; C.diffuse_bounces = 4
    luz('AREA', (XI + .5, WY - 1.5, WZ), (0, -1, 9), 900, 8, 11); luz('AREA', (3, -22, 26), (0, -1, 8), 1500, 14, 10); luz('AREA', (12, -9, 20), (1, -1, 9), 160, 6, 6)
elif pase == 'T':
    C.max_bounces = 8; C.diffuse_bounces = 2; m = mat('pant', (.85, .95, 1), 1, em=9); pan.data.materials.clear(); pan.data.materials.append(m)
    o = luz('AREA', (0, 0, 0), (0, 0, 1), 26, .7, 1.5); o.parent = ce; o.location = (0, 0, .11); o.rotation_euler = (math.pi, 0, 0)
else:
    C.max_bounces = 0; C.transparent_max_bounces = 4; S.render.film_transparent = False; M = bpy.data.materials.new('ov'); M.use_nodes = True; t = M.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0])
    if pase == 'P': g = t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'], e.inputs[0]); C.samples = 1; S.render.filter_size = .01; off = t.nodes.new('ShaderNodeVectorMath'); off.inputs[1].default_value = (100, 100, 100); t.links.new(g.outputs['Position'], off.inputs[0]); t.links.new(off.outputs[0], e.inputs[0])
    else:
        i_ = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(i_.outputs['Color'], e.inputs[0])
        for q in bpy.data.objects: q.color = (0, 0, 0, 1)
        for n, c in (('cielo', (1, 0, 0, 1)), ('papel', (0, 1, 0, 1)), ('bota', (0, 0, 1, 1)), ('pantalla', (1, 1, 0, 1)), ('vaso', (0, 1, 1, 1)), ('marco', (1, 0, 1, 1))):
            for q in ID.get(n, []): q.color = c
    bpy.context.view_layer.material_override = M
for n in oculta:
    mdo = n[-1]; n_ = n.rstrip('*')
    for q in ID.get(n_, []):
        if mdo == '*': q.visible_camera = False   # no se ve pero hace sombra
        else: q.hide_render = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, ESC; S.view_settings.view_transform = 'Raw' if pase in 'PG' else 'Standard'; S.render.dither_intensity = 0
S.render.threads_mode = 'FIXED'; S.render.threads = 2
im = S.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '32' if pase == 'P' else '16'; im.color_mode = 'RGB'
nom = f'{toma}_{est}_{pase}{suf}' + ''.join('_' + n.replace('*', 'x') for n in oculta); S.render.filepath = f'{sal}/{nom}.exr'; bpy.context.view_layer.update()
import json; from bpy_extras.object_utils import world_to_camera_view as w2c
def px(p): c = w2c(S, co, V(p)); return [round(c.x * 1080, 2), round((1 - c.y) * 1920, 2)]
json.dump({'logo': [px(cv.matrix_world @ V((x, -.09 * (1 - (2 * x / .98) ** 2) + .0165, 1.95 * (1 - 247 / 1950)))) for x in (-.2, 0, .2)], 'pantalla': [px(pan.matrix_world @ V((x, y, 0))) for x, y in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))], 'boca': px((boca.x, boca.y, Z0 + 2.4)), 'arriba': px((boca.x, boca.y, Z0 + 3.4)), 'ventana': [px((XI + .06, WY + a * WW / 2, WZ + b * WH / 2)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]}, open(f'{sal}/{toma}.json', 'w'))
bpy.ops.render.render(write_still=True)
q = bpy.data.images.load(S.render.filepath, check_existing=False); q.colorspace_settings.name = 'Non-Color'; w, h = q.size; a = np.empty(w * h * 4, np.float32); q.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]
np.save(f'{sal}/{nom}.npy', a.astype(np.float32 if pase == 'P' else np.float16)); os.remove(S.render.filepath); print('LISTO', nom)
