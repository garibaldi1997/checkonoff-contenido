"""La calle: porton menta corredizo, timbre, bugambilia y letrero. Todo en metros; el muro esta en y=0 y la calle hacia -y.
python escena.py <tx> <salida> <toma> [muestras] [escala%] [cuadros a-b]
A wide cerrado · As lo mismo en sombra · B celular en mano · C timbre (secuencia) · D bajo el porton · F foto de la checada · H letrero (muro y rama por separado) · I porton entreabierto
Deja <toma>.png, <toma>.json (puntos en pixeles) y, donde se ve el perro, <toma>_h.png (mascara del hueco)."""
import bpy, sys, math, json, os, numpy as np
from mathutils import Vector as V, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
TX, SAL, TOMA = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 24; ESC = int(sys.argv[5]) if len(sys.argv) > 5 else 40; CUAD = sys.argv[6] if len(sys.argv) > 6 else None
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; rn = np.random.default_rng(7)
ABRE = .33 if TOMA in 'FGI' else .012   # cuanto esta corrido el porton
# ---------- materiales
class M_:
    def __init__(s, n, c=(.8, .8, .8), r=.6, m=0.):
        s.m = bpy.data.materials.new(n); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.b.inputs['Base Color'].default_value = (*c, 1); s.b.inputs['Roughness'].default_value = r; s.b.inputs['Metallic'].default_value = m; s.tc = None
    def n(s, k, **kw):
        q = s.t.nodes.new('ShaderNode' + k)
        for a, v in kw.items(): q.inputs[a.replace('_', ' ')].default_value = v
        return q
    def l(s, a, b): s.t.links.new(a, b); return s
    def ruido(s, esc, det=6, dis=0., vec=(1, 1, 1)):
        g = s.n('NewGeometry') if s.tc is None else s.tc; s.tc = g; mp = s.n('Mapping'); mp.inputs['Scale'].default_value = vec; s.l(g.outputs['Position'], mp.inputs[0]); q = s.n('TexNoise', Scale=esc, Detail=det, Distortion=dis); s.l(mp.outputs[0], q.inputs['Vector']); return q.outputs[0]
    def rampa(s, f, a, b, ca=(0, 0, 0), cb=(1, 1, 1)):
        q = s.n('ValToRGB'); e = q.color_ramp.elements; e[0].position, e[1].position = a, b; e[0].color, e[1].color = (*ca, 1), (*cb, 1); s.l(f, q.inputs[0]); return q.outputs[0]
    def mezcla(s, f, a, b, modo='MIX'):
        q = s.t.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = modo
        for k, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'links') or hasattr(v, 'is_output'): s.l(v, q.inputs[k])
            else: q.inputs[k].default_value = v if k == 0 else (*v, 1)
        return q.outputs[2]
    def mate(s, op, a, b):
        q = s.t.nodes.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b)):
            if hasattr(v, 'is_output'): s.l(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    def eje(s, k):
        if s.tc is None: s.tc = s.n('NewGeometry')
        q = s.n('SeparateXYZ'); s.l(s.tc.outputs['Position'], q.inputs[0]); return q.outputs[k]
    def color(s, c): s.l(c, s.b.inputs['Base Color']); return s
    def relieve(s, h, f=.3, d=.004, sobre=None):
        q = s.n('Bump', Strength=f, Distance=d); s.l(h, q.inputs['Height']); 
        if sobre is not None: s.l(sobre, q.inputs['Normal'])
        s.l(q.outputs[0], s.b.inputs['Normal']); return q.outputs[0]
def cal():
    m = M_('cal', r=.93); z = m.eje(2); a = m.ruido(2.2, 8, .6); b = m.ruido(11, 8); base = m.mezcla(m.rampa(a, .35, .7), (.80, .77, .70), (.90, .885, .84)); hum = m.mate('MULTIPLY', m.rampa(z, .0, .62, (1, 1, 1), (0, 0, 0)), m.rampa(b, .3, .62)); base = m.mezcla(m.mate('MULTIPLY', hum, .6), base, (.50, .42, .32))
    esc = m.ruido(1.1, 5, 0, (9, 9, .5)); base = m.mezcla(m.mate('MULTIPLY', m.rampa(esc, .56, .74), .22), base, (.52, .47, .40)); m.color(base); f = m.ruido(75, 6); g = m.ruido(9, 4); m.relieve(m.mate('ADD', m.mate('MULTIPLY', f, .35), g), .55, .010); return m.m
def menta(claro=(.20, .57, .42), r=.42, ox=1.):
    m = M_('menta', r=r); z = m.eje(2); a = m.ruido(1.6, 6, .3); b = m.ruido(26, 9, .4); c = m.ruido(5, 7, .3); q = tuple(x * .80 for x in claro); base = m.mezcla(m.rampa(a, .3, .7), q, claro)
    chor = m.ruido(1.3, 4, 0, (14, 14, .35)); base = m.mezcla(m.mate('MULTIPLY', m.rampa(chor, .55, .8), .20), base, (.34, .40, .31))
    abajo = m.rampa(z, .12, .55, (.30, .30, .30), (0, 0, 0)); s = m.mate('ADD', m.mate('MULTIPLY', b, .52), m.mate('MULTIPLY', c, .48)); s = m.mate('ADD', s, m.mate('MULTIPLY', abajo, .55 * ox)); mk = m.rampa(s, .655, .675); halo = m.rampa(s, .60, .67); base = m.mezcla(m.mate('MULTIPLY', halo, .35), base, (.42, .30, .17)); col = m.mezcla(mk, base, m.mezcla(m.rampa(b, .4, .7), (.12, .045, .02), (.30, .12, .045))); m.color(col)
    m.l(m.mezcla(mk, (r, r, r), (.92, .92, .92)), m.b.inputs['Roughness']); h = m.mate('SUBTRACT', m.mate('MULTIPLY', m.ruido(60, 3), .10), mk); m.relieve(h, .35, .0025); return m.m
def cemento(c1=(.42, .40, .37), c2=(.56, .54, .50)):
    m = M_('cemento', r=.95); a = m.ruido(1.7, 9, .5); b = m.ruido(170, 4); c = m.mezcla(m.rampa(a, .3, .72), c1, c2); c = m.mezcla(m.mate('MULTIPLY', m.rampa(b, .52, .70), .55), c, tuple(x * .55 for x in c1)); m.color(c); m.relieve(m.mate('ADD', m.mate('MULTIPLY', m.ruido(260, 4), .55), m.ruido(38, 6)), .45, .003); return m.m
def liso(n, c, r=.5, m=0, g=0, gf=.2):
    q = M_(n, c, r, m)
    if g: q.relieve(q.ruido(g, 5), gf, .002)
    return q.m
# ---------- piezas
def nuevo(n, me, m):
    o = bpy.data.objects.new(n, me); COL.objects.link(o)
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    return o
def caja(n, x, y, z, m, bev=.004, rot=(0, 0, 0), seg=3):
    d = [b - a for a, b in (x, y, z)]; me = bpy.data.meshes.new(n); v = [(sx * d[0] / 2, sy * d[1] / 2, sz * d[2] / 2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = nuevo(n, me, m); o.location = [(a + b) / 2 for a, b in (x, y, z)]; o.rotation_euler = rot
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(d) * .45); b.segments = seg; me.polygons.foreach_set('use_smooth', [True] * 6)
    return o
def cil(n, r, h, p, m, eje='y', v=48, bev=.0015):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=p, rotation=(math.pi / 2, 0, 0) if eje == 'y' else (0, math.pi / 2, 0) if eje == 'x' else (0, 0, 0)); o = bpy.context.object; o.name = n; o.data.materials.append(m)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'ANGLE'
    bpy.ops.object.shade_auto_smooth(angle=.8); return o
def cable(n, P, r, m, cyc=False):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new('NURBS'); s.points.add(len(P) - 1); s.use_cyclic_u = cyc; s.use_endpoint_u = True; s.order_u = 3
    for q, p in zip(s.points, P): q.co = (*p, 1)
    o = bpy.data.objects.new(n, c); COL.objects.link(o); c.materials.append(m); return o
def malla(n, P, F, m, sub=0, liso_=True):
    me = bpy.data.meshes.new(n); me.from_pydata(np.asarray(P).tolist(), [], np.asarray(F).tolist()); o = nuevo(n, me, m); me.polygons.foreach_set('use_smooth', [liso_] * len(me.polygons)); me.update()
    if sub: x = o.modifiers.new('s', 'SUBSURF'); x.levels = x.render_levels = sub
    return o
# ---------- calle
CAL, MEN, CEM = cal(), menta(), cemento(); MEN2 = menta((.15, .47, .34), .45); INOX = liso('acero', (.55, .54, .52), .32, 1., 90, .15); NEG = liso('negro', (.02, .02, .022), .5)
XD = .55; YP = .17  # orilla del hueco y plano del porton
caja('murod', (XD, 4.5), (0, .32), (-.02, 2.72), CAL, .012); caja('muroi', (-6, -2.2), (0, .32), (-.02, 2.72), CAL, .012); caja('dintel', (-2.2, XD), (0, .32), (2.27, 2.72), CAL, .010); caja('remate', (-6, 4.5), (-.05, .37), (2.70, 2.78), cemento((.50, .36, .27), (.62, .46, .35)), .012)
for i in range(-5, 5): caja('banq', (i * .92 + .10, i * .92 + 1.012), (-1.55, .30), (-.12, -.002 - .002 * (i % 2)), CEM, .006)
caja('fondoj', (-6, 6), (-1.5, .32), (-.14, -.012), liso('junta', (.12, .11, .10), 1.), 0); caja('guarn', (-6, 6), (-1.72, -1.555), (-.16, -.004), cemento((.50, .42, .12), (.62, .52, .16)), .02); caja('calle', (-9, 9), (-14, -1.72), (-.3, -.15), cemento((.10, .10, .105), (.17, .17, .175)), 0)
PAT = cemento((.40, .27, .20), (.50, .35, .26)); caja('patio', (-6, 6), (.32, 7), (-.12, -.006), PAT, 0); caja('casa', (-6, 6), (4.6, 4.9), (0, 3.4), liso('casa', (.78, .66, .48), .9, 0, 9, .5), 0); caja('puerta', (.15, .95), (4.55, 4.62), (0, 2.1), liso('pta', (.20, .10, .05), .5), .01)
# riel y porton: lamina con costillas dentro de un marco de tubo
Z0 = .165; X1 = XD - ABRE; X0 = X1 - 2.75; caja('riel', (-5, XD), (YP - .012, YP + .012), (-.004, .012), INOX, .002)
caja('mar1', (X0, X1), (YP - .022, YP + .022), (Z0, Z0 + .055), MEN2, .004); caja('mar2', (X0, X1), (YP - .022, YP + .022), (2.17, 2.225), MEN2, .004); caja('mar3', (X1 - .055, X1), (YP - .0225, YP + .0225), (Z0, 2.225), MEN2, .004); caja('mar4', (X0, X1), (YP - .0215, YP + .0215), (1.10, 1.155), MEN2, .004)
xs = np.arange(X0, X1 + 1e-6, .0125); p = ((xs - X1) / .125) % 1.; zz = np.where((p > .30) & (p < .62), -.017, np.where((p >= .22) & (p <= .30), -.017 * (p - .22) / .08, np.where((p >= .62) & (p <= .70), -.017 * (.70 - p) / .08, 0.))); nz = 24; L = [(x, YP + .004 + d, z) for z in np.linspace(Z0 + .03, 2.20, nz) for x, d in zip(xs, zz)]; k = len(xs); malla('lamina', L, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(nz - 1) for i in range(k - 1)], MEN)
for x in (X1 - .35, X0 + .4): cil('rueda', .05, .03, (x, YP, .056), INOX, 'y')
for x in (X1 - .35,): caja('hq', (x - .03, x + .03), (YP - .026, YP + .026), (.06, Z0 + .01), MEN2, .003)
cil('jal1', .012, .05, (X1 - .16, YP - .04, 1.34), INOX); cil('jal2', .012, .05, (X1 - .16, YP - .04, 1.52), INOX); cable('jal', [(X1 - .16, YP - .062, 1.31), (X1 - .16, YP - .064, 1.43), (X1 - .16, YP - .062, 1.55)], .012, INOX)
# cadena: del marco a una argolla del muro
def eslabon(c, d, g):
    d = V(d).normalized(); u = d.cross(V((0, 0, 1)) if abs(d.z) < .8 else V((1, 0, 0))).normalized(); w = d.cross(u); u = u * math.cos(g) + w * math.sin(g); P = []
    for a in np.linspace(0, 2 * math.pi, 20, False): P.append(V(c) + d * (.0135 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a))) + u * (.0085 * math.sin(a)))
    cable('esl', P, .0027, INOX, True)
def cadena(a, b, flecha):
    a, b = V(a), V(b); n = 200; P = [a.lerp(b, i / n) - V((0, 0, flecha * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; ac = np.concatenate([[0], np.cumsum([(P[i + 1] - P[i]).length for i in range(n)])]); m = int(ac[-1] / .0215)
    for i in range(m + 1): s = ac[-1] * i / m; j = min(np.searchsorted(ac, s), n - 1); eslabon(P[j], P[min(j + 1, n)] - P[max(j - 1, 0)], (i % 2) * math.pi / 2 + .3)
AR = (XD + .045, -.012, 1.27); cadena((X1 - .03, YP - .03, 1.27), AR, .012 if ABRE > .1 else .115); cil('arg', .011, .03, (AR[0], -.006, AR[2]), INOX)
# timbre: cajita amarillenta que ya vio muchos soles
TB = V((.83, 0, 1.36)); HUE = liso('timbre', (.74, .67, .50), .38, 0, 160, .1); HUE2 = liso('boton', (.86, .82, .72), .28); caja('tbase', (TB.x - .045, TB.x + .045), (-.012, .0), (TB.z - .066, TB.z + .066), HUE, .005); caja('tcaja', (TB.x - .039, TB.x + .039), (-.030, -.010), (TB.z - .060, TB.z + .060), HUE, .009, seg=5)
cil('aro', .0205, .006, (TB.x, -.032, TB.z - .012), liso('aro', (.30, .28, .25), .35, .6), bev=.002); BOT = cil('boton', .0165, .013, (TB.x, -.036, TB.z - .012), HUE2, bev=.004)
caja('foco', (TB.x - .012, TB.x + .012), (-.032, -.028), (TB.z + .030, TB.z + .037), liso('foco', (.10, .03, .025), .2), .0015); [cil('tor', .0036, .003, (TB.x, -.0305, TB.z + s * .049), INOX, bev=.0008) for s in (-1, 1)]
CAB = liso('cable', (.62, .60, .55), .5); cable('cb', [(TB.x + .004, -.008, TB.z + .06), (TB.x + .006, -.010, TB.z + .5), (TB.x + .000, -.008, 2.0), (TB.x + .01, -.010, 2.72)], .0042, CAB)
cable('suelto', [(TB.x - .012, -.010, TB.z - .064), (TB.x - .016, -.014, TB.z - .085), (TB.x - .004, -.026, TB.z - .104), (TB.x + .010, -.030, TB.z - .098)], .0024, CAB); cable('cobre', [(TB.x + .010, -.030, TB.z - .098), (TB.x + .018, -.032, TB.z - .090)], .0011, liso('cobre', (.75, .32, .12), .3, 1.))
# numero de la casa
def letra(t, tam, p, m, ex=.004):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = tam; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = ex; c.bevel_depth = .0012; o = bpy.data.objects.new('t', c); COL.objects.link(o); o.location = p; o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(m); return o
letra('27', .15, (TB.x + .01, -.008, 1.74), liso('num', (.03, .035, .04), .4, .5))
# letrero
LE = V((1.215, -.012, 1.33)); LW, LH = .46, .3286; me = bpy.data.meshes.new('let'); gx, gz = 12, 10; P, F, UVs = [], [], []
for j in range(gz + 1):
    for i in range(gx + 1): u, v = i / gx, j / gz; P.append(((u - .5) * LW, -.006 * math.sin(u * 3.1) - .004 * v, (v - .5) * LH)); UVs.append((u, v))
F = [(j * (gx + 1) + i, j * (gx + 1) + i + 1, (j + 1) * (gx + 1) + i + 1, (j + 1) * (gx + 1) + i) for j in range(gz) for i in range(gx)]; ml = M_('letrero', r=.75); ti = ml.n('TexImage'); ti.image = bpy.data.images.load(TX + '/letrero.png'); ml.color(ti.outputs[0]); ti.interpolation = 'Cubic'
let = malla('letrero', P, F, ml.m); uv = let.data.uv_layers.new(); [setattr(uv.data[l], 'uv', UVs[let.data.loops[l].vertex_index]) for l in range(len(let.data.loops))]; let.location = LE; let.rotation_euler = (0, math.radians(1.6), 0); x = let.modifiers.new('g', 'SOLIDIFY'); x.thickness = .006; x.offset = 1
for s in (-1, 1): cil('clavo', .005, .008, (LE.x + s * .20, -.024, LE.z + .142 - s * .005), INOX, bev=.001)
# ---------- bugambilia: ramas arqueadas con bracteas de papel, todo en una malla por grupo
def petalo(l, a, curva, plie, n=4):
    P = []; F = []
    for i in range(n + 1):
        u = i / n; w = a * math.sin(math.pi * min(u * .86 + .10, 1)) ** .8 * (1 if u < 1 else .02); y = l * u; z = curva * l * u * u
        for s in (-1, -.5, 0, .5, 1): P.append((s * w, y, z + plie * w * abs(s) - (.0008 if s == 0 else 0)))
    for i in range(n):
        for j in range(4): q = i * 5 + j; F.append((q, q + 1, q + 6, q + 5))
    return np.array(P), np.array(F)
def giro(n, r):
    n = n / np.linalg.norm(n); t = r.normal(size=3); t -= n * (t @ n); t /= np.linalg.norm(t); return np.stack([t, np.cross(n, t), n], 1)
BR = [petalo(.036, .0155, c, p) for c, p in ((.35, .25), (.1, .5), (.55, .1), (-.15, .35))]; HO = [petalo(.052, .017, c, p) for c, p in ((-.25, .35), (-.5, .2), (.1, .5))]; FL = petalo(.013, .0022, .1, .2, 2)
def mata(n, ramas, dens, hojas, r, mats, piv=None, radio=.10):
    """ramas: listas de puntos; dens: racimos por metro"""
    PP, FF, CC, k = [], [], [], 0
    def pon(pf, M, o, c):
        nonlocal k; p, f = pf; PP.append(p @ M.T + o); FF.append(f + k); CC.append(np.full(len(f), c)); k += len(p)
    tallos = []
    for R in ramas:
        R = np.array(R, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]); tallos.append(R); m = int(s[-1] * dens)
        for _ in range(m):
            t = r.uniform(.04, 1) ** .85 * s[-1]; c = np.array([np.interp(t, s, R[:, j]) for j in range(3)]); d = r.normal(size=3) * [1, .75, 1]; d /= np.linalg.norm(d); d[1] -= .35; ra = radio * r.uniform(.25, 1.1); c = c + d * ra
            if c[1] > -.022: c[1] = -.022 - abs(r.normal() * .015)
            G = giro(d + np.array([0, -.75, .35]) + r.normal(size=3) * .45, r); tono = r.integers(0, 3); e = r.uniform(.8, 1.2)
            for a in range(3): th = a * 2.094 + r.uniform(-.25, .25); el = r.uniform(.45, 1.0); Rz = np.array([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(el), -math.sin(el)], [0, math.sin(el), math.cos(el)]]); pon(BR[r.integers(4)], G @ Rz @ Rx * e, c, tono)
            for a in range(2): pon(FL, G @ np.array([[1, 0, 0], [0, .3, -1], [0, 1, .3]]) + 0., c + G[:, 0] * .003 * a, 5)
        for _ in range(int(s[-1] * hojas)):
            t = r.uniform(0, 1) * s[-1]; c = np.array([np.interp(t, s, R[:, j]) for j in range(3)]); d = r.normal(size=3); d /= np.linalg.norm(d); d[1] -= .15; c = c + d * radio * r.uniform(.1, .85); c[1] = min(c[1], -.02 - .02 * r.random()); G = giro(np.array([0, -.6, .8]) + r.normal(size=3) * .55, r); pon(HO[r.integers(3)], G * r.uniform(.75, 1.25), c, 3 + r.integers(0, 2))
    P = np.vstack(PP); F = np.vstack(FF); C = np.concatenate(CC); piv = np.zeros(3) if piv is None else np.array(piv); me = bpy.data.meshes.new(n); me.from_pydata((P - piv).tolist(), [], F.tolist()); o = nuevo(n, me, mats); me.polygons.foreach_set('material_index', C.astype(np.int32)); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); o.location = piv
    for R in tallos: c = cable(n + 't', [V(p - piv) for p in R], .0042, TAL); c.parent = o
    return o
def papel(n, c, tr=.5):
    m = M_(n, c, .62); g = m.n('BsdfTranslucent'); g.inputs[0].default_value = (*[min(1, x * 1.15) for x in c], 1); x = m.n('MixShader'); x.inputs[0].default_value = tr; o = m.t.nodes['Material Output']; m.l(m.b.outputs[0], x.inputs[1]); m.l(g.outputs[0], x.inputs[2]); m.l(x.outputs[0], o.inputs['Surface']); return m.m
TAL = liso('tallo', (.10, .065, .035), .8); BUG = [papel('b1', (.74, .035, .30)), papel('b2', (.83, .07, .40)), papel('b3', (.62, .02, .27)), papel('h1', (.055, .16, .035), .3), papel('h2', (.10, .24, .055), .35), papel('f', (.92, .86, .62), .2)]
def arco(p, d, l, cae, r, n=9):
    P = [np.array(p, float)]; d = np.array(d, float)
    for i in range(n): d = d + np.array([r.normal() * .10, r.normal() * .05, -cae]); d /= np.linalg.norm(d); q = P[-1] + d * l / n; q[1] = np.clip(q[1], -.42, -.045); P.append(q)
    return P
r = np.random.default_rng(21); fondo = []
for i in range(34): fondo.append(arco((1.50 + r.uniform(-.1, .5), -.10, r.uniform(1.2, 2.75)), (r.uniform(-.55, 1), r.uniform(-.7, -.1), r.uniform(.1, .9)), r.uniform(.5, 1.0), .16, r))
for i in range(16): fondo.append(arco((r.uniform(1.15, 2.6), -.05, 2.80), (r.uniform(-.8, .5), -.5, .25), r.uniform(.4, .75), .20, r))
fondo = [R for R in fondo if not (min(p[0] for p in R) < 1.46 and any(p[0] < 1.52 and 1.08 < p[2] < 1.62 for p in R)) and min(p[0] for p in R) > .98]
for x in (1.62, 1.74, 1.86): cable('tronco', [(x, -.09, 0), (x - .04, -.12, .5), (x + .03, -.09, 1.0), (x - .05, -.08, 1.7), (x + .02, -.07, 2.5)], .016, TAL)
baja = [arco((1.75 + r.uniform(-.2, .3), -.12, r.uniform(.35, 1.1)), (r.uniform(-.7, .9), -.5, .5), r.uniform(.4, .7), .17, r) for i in range(14)]; baja = [R for R in baja if not any(p[0] < 1.50 and p[2] > 1.02 for p in R)]
RAP = bool(os.environ.get('RAPIDO')); mata('fondo', (fondo + baja)[:2 if RAP else None], 150, 62, r, BUG, None, .15)
PIV = (1.60, -.13, 1.96); r = np.random.default_rng(5); rama = []
for tx, tz in ((1.00, 1.45), (.99, 1.33), (1.03, 1.22), (1.13, 1.17), (1.24, 1.15), (1.35, 1.17), (1.44, 1.22), (1.10, 1.34), (1.22, 1.30), (1.33, 1.31), (1.14, 1.50), (1.30, 1.48)):  # cada vara cae frente a un pedazo del letrero
    a, c = np.array(PIV), np.array((tx + r.normal() * .015, -.13 - .05 * r.random(), tz)); b = (a + c) / 2 + np.array([-.14 * r.random() - .02, -.10, .16]); rama.append([a * (1 - u) ** 2 + 2 * b * u * (1 - u) + c * u * u for u in np.linspace(0, 1, 12)])
RAMA = mata('rama', rama[:1 if RAP else None], 105, 52, r, BUG, PIV, .085)
# hojas y bracteas caidas en la banqueta
r = np.random.default_rng(9)
for i in range(46):
    p, f = BR[r.integers(4)] if r.random() < .8 else HO[1]; G = giro(np.array([0, 0, 1.]) + r.normal(size=3) * .25, r); o = malla('caida', p @ G.T * 1.0 + np.array([1.35 + r.normal() * .55, -abs(r.normal()) * .38 - .05, .006]), f, BUG[r.integers(0, 3)] if len(p) else BUG[0])
# ---------- la mano con guante de carnaza y el tecnico
CAR = M_('guante', r=.9); hu = CAR.n('Attribute'); hu.attribute_name = 'H'; ob = CAR.n('TexCoord'); sp = CAR.n('SeparateXYZ'); CAR.l(ob.outputs['Object'], sp.inputs[0])
hk = CAR.rampa(CAR.mate('ADD', hu.outputs['Fac'], CAR.mate('MULTIPLY', CAR.mate('SUBTRACT', CAR.ruido(130, 3), .5), .35)), .49, .52)
pt = CAR.mate('ADD', CAR.mate('MULTIPLY', CAR.mate('SINE', CAR.mate('MULTIPLY', sp.outputs[1], 3700.), 0.), .5), CAR.mate('MULTIPLY', CAR.mate('SINE', CAR.mate('MULTIPLY', sp.outputs[0], 4300.), 0.), .5)); pt = CAR.mate('MULTIPLY', CAR.mate('ADD', pt, 1.), .5)
tej = CAR.mezcla(pt, (.46, .46, .44), (.68, .67, .63)); tej = CAR.mezcla(CAR.mate('MULTIPLY', CAR.rampa(CAR.ruido(30, 6), .45, .75), .45), tej, (.30, .25, .19)); CAR.color(CAR.mezcla(hk, tej, CAR.mezcla(CAR.rampa(CAR.ruido(45, 7, .6), .45, .75), (.022, .040, .075), (.09, .11, .14))))
CAR.l(CAR.mezcla(hk, (.95, .95, .95), (.52, .52, .52)), CAR.b.inputs['Roughness']); CAR.relieve(CAR.mate('ADD', CAR.mate('MULTIPLY', pt, CAR.mate('SUBTRACT', 1., hk)), CAR.mate('ADD', CAR.mate('MULTIPLY', hk, .9), CAR.mate('MULTIPLY', CAR.mate('MULTIPLY', CAR.ruido(75, 6, 1.6), 3.2), hk))), .75, .0011); CAR = CAR.m
MEZ = M_('mezclilla', (.045, .085, .19), .9); MEZ.relieve(MEZ.ruido(900, 2, 0, (1, 1, .2)), .5, .0006); MEZ = MEZ.m
def guante(k, M):
    g = np.load(TX + '/gente.npz'); P, F = g[k + 'V'], g[k + 'F']; Pn = g[k + 'P']; cor = Pn[F].min(1) > .12; o = bpy.data.objects.new('mano', None); COL.objects.link(o)
    u, i = np.unique(F[cor], return_inverse=True); a = malla('guante', P[u], i.reshape(-1, 3), CAR, 2); a.parent = o; at = a.data.attributes.new('H', 'FLOAT', 'POINT'); at.data.foreach_set('value', g[k + 'H'][u].astype(np.float32))
    w = np.linspace(0, 2 * math.pi, 40, False); c0 = P[(P[:, 1] < .012) & (P[:, 1] > -.015)].mean(0); an = np.array([np.ptp(P[(P[:, 1] < .012) & (P[:, 1] > -.015)][:, j]) / 2 for j in (0, 2)])
    def funda(ys, fs, m, n, s, dz=0): 
        Q = [(c0[0] + math.cos(a_) * an[0] * f * (1 + .035 * math.sin(3 * a_ + s + y * 40)), y, c0[2] + dz * y + math.sin(a_) * an[1] * f * (1 + .05 * math.sin(2 * a_ + s))) for y, f in zip(ys, fs) for a_ in w]; k_ = 40; F_ = [(j * k_ + i, j * k_ + (i + 1) % k_, (j + 1) * k_ + (i + 1) % k_, (j + 1) * k_ + i) for j in range(len(ys) - 1) for i in range(k_)]; q = malla(n, Q, F_, m, 1); q.parent = o; x = q.modifiers.new('g', 'SOLIDIFY'); x.thickness = .002; return q
    funda([.022, .012, -.002, -.012, -.030, -.055, -.080, -.083, -.080], [1.05, 1.10, 1.10, 1.16, 1.26, 1.34, 1.44, 1.42, 1.36], CAR, 'puno', .4); funda([-.05, -.09, -.14, -.22, -.34, -.5], [1.05, 1.20, 1.30, 1.42, 1.55, 1.72], MEZ, 'manga', 1.7)
    cable('costura', [(c0[0] + math.cos(a_) * an[0] * 1.115, .006, c0[2] + math.sin(a_) * an[1] * 1.13) for a_ in w], .0011, liso('hilo', (.85, .78, .6), .8), True).parent = o
    o.matrix_world = M; return o
def marco(o, x, y, z=None):
    """matriz con ejes: x hacia el pulgar, y hacia los dedos"""
    y = V(y).normalized(); x = V(x); x = (x - y * x.dot(y)).normalized(); z = x.cross(y); return Matrix(((x.x, y.x, z.x, o[0]), (x.y, y.y, z.y, o[1]), (x.z, y.z, z.z, o[2]), (0, 0, 0, 1)))
# ---------- luz
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); ra = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], ra.inputs[0]); nt.links.new(ra.outputs[0], bg.inputs[0]); e = ra.color_ramp.elements; e[0].position, e[0].color = 0., (.62, .60, .55, 1); e[1].position, e[1].color = .75, (.05, .24, .72, 1); q = e.new(.06); q.color = (.42, .68, .95, 1); bg.inputs[1].default_value = .50
SOL = V((.40, .84, -.60)).normalized(); l = bpy.data.lights.new('sol', 'SUN'); l.energy = 0. if TOMA == 'As' else 5.2; l.color = (1, .925, .80); l.angle = .011; o = bpy.data.objects.new('sol', l); COL.objects.link(o); o.rotation_euler = SOL.to_track_quat('-Z', 'Y').to_euler()
# ---------- camaras
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); COL.objects.link(co); S.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_start = .02; cd.clip_end = 100
CM = {'A': ((.42, -5.4, 1.42), (.50, 0, 1.33), 38.5, None), 'B': ((-.10, -1.55, 1.42), (-.05, .1, 1.30), 50, 6.), 'C': ((.66, -.56, 1.47), (.862, 0, 1.325), 40, 5.), 'D': ((-.10, -1.10, .185), (-.05, .3, .165), 32, 5.6),
      'F': ((.58, -1.66, 1.92), (.60, .10, .86), 63, None), 'H': ((1.13, -1.05, 1.41), (1.232, 0, 1.315), 53, 5.6), 'I': ((.09, -3.1, .70), (.13, 0, .62), 34, None)}; CM['G'] = CM['F']
pos, mira, vf, fst = CM[TOMA[0]]; co.location = pos; co.rotation_euler = (V(mira) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 12 / math.tan(math.radians(vf) / 2)
if TOMA in 'FG': co.rotation_euler.rotate_axis('Z', math.radians(-4))
if fst: cd.dof.use_dof = True; cd.dof.aperture_fstop = fst; cd.dof.focus_distance = (V(mira) - V(pos)).length
RX, RY = (1440, 1920) if TOMA in 'FG' else (1080, 1920)
# ---------- lo propio de cada toma
CEL = None
if TOMA == 'C':
    PUNTA = V((TB.x - .007, -.043, TB.z - .012)); g = np.load(TX + '/gente.npz'); q = g['dV']; tip = V(q[q[:, 1].argmax()]); dirg = V((-.30, .70, .50)); xg = V((-.80, -.45, .10)); 
    def pose_c(d, hund):
        M = marco((0, 0, 0), xg, dirg); of = M @ tip; g_ = PUNTA - of + V((.0, hund, 0)) - dirg.normalized() * d; M.translation = g_; return M
    MANO = guante('d', pose_c(.05, 0))
if TOMA == 'B':
    CEL = V((-.035, -1.13, 1.345)); cw, ch = .076, .158; g_ = bpy.data.objects.new('cel', None); COL.objects.link(g_); vid = liso('vidrio', (.01, .011, .014), .06); a = caja('cuerpo', (-cw / 2, cw / 2), (-.0045, .0045), (-ch / 2, ch / 2), liso('marcoc', (.05, .055, .065), .3, .7), .0044, seg=6); a.parent = g_; pa = M_('pant', (.0, .0, .0), .10); pa.b.inputs['Emission Color'].default_value = (.9, .95, 1, 1); pa.b.inputs['Emission Strength'].default_value = 0.
    b_ = caja('pantalla', (-cw / 2 + .0035, cw / 2 - .0035), (-.0052, -.004), (-ch / 2 + .004, ch / 2 - .004), pa.m, .0006); b_.parent = g_; g_.location = CEL; g_.rotation_euler = (math.radians(-9), math.radians(5), math.radians(6)); cd.dof.focus_distance = (CEL - V(pos)).length; cd.dof.aperture_fstop = 9.
    M = marco(CEL + V((.050, .040, -.110)), (.90, -.12, .42), (-.44, .06, .90)); MANO = guante('a', M)
if TOMA in 'FG':
    g = np.load(TX + '/gente.npz'); P = g['tV'].copy(); C = g['tC']; F = g['tF']; tr = g['tr']; P = np.stack([-P[:, 2], P[:, 0], P[:, 1]], 1)  # y arriba -> z arriba
    ang = math.radians(float(os.environ.get('GIRO', 26))); ce = P.mean(0) * [1, 1, 0]; P = (P - ce) @ np.array([[math.cos(ang), -math.sin(ang), 0], [math.sin(ang), math.cos(ang), 0], [0, 0, 1]]).T + np.array([float(os.environ.get('TX', .19)), -1.02, -.17]); me = bpy.data.meshes.new('tec'); me.from_pydata(P.tolist(), [], F.tolist()); o = nuevo('tec', me, None or [liso('x', (.5, .5, .5))]); me.polygons.foreach_set('use_smooth', [True] * len(F)); at = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); m = M_('ropa', r=.9); vc = m.n('Attribute'); vc.attribute_name = 'C'; m.color(vc.outputs[0]); m.relieve(m.ruido(500, 3), .3, .001); me.materials.clear(); me.materials.append(m.m); x = o.modifiers.new('s', 'SUBSURF'); x.levels = x.render_levels = 1
# ---------- render
S.render.engine = 'CYCLES'; S.cycles.samples = N; S.cycles.use_denoising = True; S.cycles.seed = 3; S.cycles.max_bounces = 7; S.cycles.diffuse_bounces = 4; S.cycles.sample_clamp_indirect = 5; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .05; S.render.threads_mode = 'FIXED'; S.render.threads = 4; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = RX, RY, ESC; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(os.environ.get('EXP', .15)); S.render.image_settings.file_format = 'PNG'
if TOMA == 'G': S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = .22, 1., .20, .84  # el pedazo del perro al letrero, de cerca
def pix(p):
    bpy.context.view_layer.update(); c = w2c(S, co, V(p)); return [round(c.x * RX, 2), round((1 - c.y) * RY, 2)]
def guarda(n):
    bpy.context.view_layer.update(); f = f'{SAL}/{n}.png'
    if os.path.exists(f): os.remove(f)
    S.render.filepath = f + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.tmp.png', f); print('LISTO', n, flush=True)
D = dict(res=[RX, RY], letrero=[pix(let.matrix_world @ V((sx * LW / 2, 0, sz * LH / 2))) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))], timbre=pix(TB), hueco=[pix((X1, .45, 0)), pix((XD, .45, 0)), pix((XD, .45, .5))], suelo=[pix((x, .45, 0)) for x in (-.5, .5)], gap=[pix((0, YP, 0)), pix((0, YP, Z0))], porton=[pix((X1 - 1, YP, 0)), pix((X1 - 1, YP, 1)), pix((X1, YP, 1))])
bpy.context.view_layer.update()
if CEL is not None: D['cel'] = [pix(b_.matrix_world @ V((sx * (cw / 2 - .0035), -.0006, sz * (ch / 2 - .004)))) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
D['cam'] = dict(pos=list(pos), M=[list(x) for x in co.matrix_world.inverted()], f=cd.lens / 24 * RY)
json.dump(D, open(f'{SAL}/{TOMA}.json', 'w'))
if TOMA == 'C':
    # 0 lejos, 1 acercandose, 2 toca, 3 hundido
    for i, (d, h) in enumerate(((.075, 0), (.040, 0), (.016, 0), (.006, 0), (0, 0), (-.0025, .0035), (-.004, .006))):
        if CUAD and str(i) not in CUAD.split(','): continue
        MANO.matrix_world = pose_c(max(d, 0), h); BOT.location.y = -.036 + h; guarda(f'C{i}')
elif TOMA == 'H':  # el muro sin la rama, y la rama sola y con transparencia, en un cuadro 1.6 veces mas amplio: reel.py la mece con el viento
    ra_ = [RAMA] + list(RAMA.children); D['pivote'] = pix(PIV); json.dump(D, open(f'{SAL}/H.json', 'w'))
    for o in ra_: o.hide_render = True
    guarda('Hm')
    for o in COL.objects: o.hide_render = o not in ra_ and o.type not in ('LIGHT', 'CAMERA')
    for o in ra_: o.hide_render = False
    cd.lens /= 1.6; S.render.resolution_x, S.render.resolution_y = int(RX * 1.6), int(RY * 1.6); S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; bg.inputs[1].default_value = .75; guarda('Hr')
else: guarda(TOMA)
if TOMA in 'DFGI' and not os.environ.get('SINH'):  # mascara del hueco: donde se ve el plano del perro
    neg = bpy.data.materials.new('n'); neg.use_nodes = True; nn = neg.node_tree; nn.nodes.clear(); e = nn.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); u = nn.nodes.new('ShaderNodeOutputMaterial'); nn.links.new(e.outputs[0], u.inputs[0]); bl = neg.copy(); bl.node_tree.nodes['Emission'].inputs[0].default_value = (1, 1, 1, 1)
    for o in COL.objects:
        if o.type in ('MESH', 'CURVE', 'FONT'):
            for i in range(len(o.data.materials)): o.data.materials[i] = neg
    malla('hueco', [(-4, .40, -.02), (XD + .2, .40, -.02), (XD + .2, .40, 2.3), (-4, .40, 2.3)], [(0, 1, 2, 3)], bl); malla('hs', [(-4, YP + .03, -.004), (XD + .2, YP + .03, -.004), (XD + .2, .40, -.004), (-4, .40, -.004)], [(0, 1, 2, 3)], bl)
    bg.inputs[1].default_value = 0; S.cycles.samples = 32; S.cycles.use_denoising = False; S.view_settings.view_transform = 'Raw'; S.view_settings.look = 'None'; S.view_settings.exposure = 0; cd.dof.use_dof = TOMA == 'D'; guarda(TOMA + '_h')
