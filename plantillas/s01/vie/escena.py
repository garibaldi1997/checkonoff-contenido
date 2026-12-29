"""Museo de la Asistencia: pluma con estambre, libreta, servilleta en marco y vitrina vacia. Todo modelado aqui, en cm.
python escena.py <texturas> <salida> <toma> [us=0,.5,1] [n=64] [esc=100] [luz=llena|tenue|p1|p2|p3|p4] [suf=]
Deja <toma><suf>_<u>.exr (imagen lineal) y, si pos=1, <toma>_<u>_pos.exr (posicion en el mundo)."""
import bpy, sys, math, pathlib, numpy as np
from mathutils import Vector as V, Matrix
AQ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQ)); from camaras import cam, ejes
TX, SAL, TOMA = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]; K = dict(a.split('=', 1) for a in sys.argv[4:]); SAL.mkdir(parents=True, exist_ok=True)
rg = np.random.default_rng(5); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; LUZ = K.get('luz', 'llena')
def mat(n, c, r=.5, m=0, coat=0, img=None, sss=0, grano=0, gf=.2, gd=.02, sheen=0, attr=None):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = (*c, 1); I['Roughness'].default_value = r; I['Metallic'].default_value = m; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .06
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.25, .2, .3)
    if sheen: I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .35; I['Sheen Tint'].default_value = (1, .95, .88, 1)
    if img: ti = t.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(img), check_existing=True); t.links.new(ti.outputs[0], I['Base Color'])
    if attr: at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = attr; t.links.new(at.outputs['Color'], I['Base Color'])
    if grano: tc = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = grano; no.inputs['Detail'].default_value = 6; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = gf; bu.inputs['Distance'].default_value = gd; t.links.new(tc.outputs['Object'], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], I['Normal'])
    return M
def vac(p=(0, 0, 0), rot=(0, 0, 0), par=None): o = bpy.data.objects.new('v', None); COL.objects.link(o); o.location = p; o.rotation_euler = rot; o.parent = par; return o
def malla(n, P, F, M, par=None, uv=None, col=None, liso=True):
    me = bpy.data.meshes.new(n); P = np.asarray(P, np.float32); F = np.asarray(F, np.int32); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); k = F.shape[1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * k); me.update(calc_edges=True)
    if uv is not None: l = me.uv_layers.new(); l.data.foreach_set('uv', np.asarray(uv, np.float32)[F.ravel()].ravel())
    if col is not None: a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(P))].astype(np.float32).ravel())
    if liso: me.shade_smooth()
    o = bpy.data.objects.new(n, me); COL.objects.link(o); me.materials.append(M); o.parent = par; return o
def rejilla(nu, nv, cerr=False):  # indices de una rejilla nu x nv (u rapido)
    i = np.arange(nu if cerr else nu - 1); j = np.arange(nv - 1); I, J = np.meshgrid(i, j); a = (J * nu + I).ravel(); b = (J * nu + (I + 1) % nu).ravel(); return np.stack([a, b, b + nu, a + nu], 1)
def caja(n, d, p, M, bev=.15, rot=(0, 0, 0), par=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(scale=True); o.name = n; o.location = p; o.rotation_euler = rot; o.data.materials.append(M); o.parent = par
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = min(bev, min(d) * .45); x.segments = 4; x.limit_method = 'NONE'
    bpy.ops.object.shade_auto_smooth(angle=.6); return o
def cil(n, r, h, p, M, rot=(0, 0, 0), par=None, bev=.03, v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v); o = bpy.context.object; o.name = n; o.location = p; o.rotation_euler = rot; o.data.materials.append(M); o.parent = par
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 3
    bpy.ops.object.shade_auto_smooth(angle=.7); return o
def marcos(P):  # transporte paralelo del marco a lo largo de una curva
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.empty_like(P); n = np.cross(T[0], (.3, .2, 1.)); n /= np.linalg.norm(n)
    for i in range(len(P)): n = n - T[i] * (n @ T[i]); n /= np.linalg.norm(n); N[i] = n
    return T, N, np.cross(T, N)
def tubos(Q, R, k):  # Q[N,m,3], R[N,m] -> malla de N tubos
    T = np.gradient(Q, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; u = np.where(np.abs(T[..., 2:]) < .8, (0, 0, 1.), (1., 0, 0)); u = np.broadcast_to(u[:, :1], T.shape) if k <= 4 else u; A = np.cross(T, u); A /= np.linalg.norm(A, axis=2, keepdims=True) + 1e-9; B = np.cross(T, A); th = np.arange(k) * 2 * np.pi / k
    P = Q[:, :, None] + R[:, :, None, None] * (A[:, :, None] * np.cos(th)[:, None] + B[:, :, None] * np.sin(th)[:, None]); N, m = Q.shape[:2]; f = rejilla(k, m, True); return P.reshape(-1, 3), (f[None] + (np.arange(N) * m * k)[:, None, None]).reshape(-1, 4)
def spl(p, paso, suav=0):
    from scipy.interpolate import splprep, splev
    p = np.asarray(p, float); tck, _ = splprep(p.T, s=suav, k=min(3, len(p) - 1)); q = np.array(splev(np.linspace(0, 1, 4000), tck)).T; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.arange(0, d[-1], paso); return np.stack([np.interp(u, d, q[:, i]) for i in range(3)], 1)
def tubo(n, p, r, M, par=None, paso=.05, k=12, recto=False): q = np.asarray(p, float) if recto else spl(p, paso); P, F = tubos(q[None], np.full((1, len(q)), r), k); return malla(n, P, F, M, par)
# ---------- estambre: 4 cabos torcidos de 8 hebras, con pelusa
NAR = np.array((.86, .15, .015)); LANA = mat('lana', NAR, .85, attr='col', sheen=.6)
def estambre(P, r, par, sem=0, pelo=260, deshil=False):
    g = np.random.default_rng(sem); T, N, B = marcos(P); m = len(P); s = np.arange(m) * np.linalg.norm(P[1] - P[0]); Q, R, C = [], [], []
    for a in range(4):
        f = 2 * np.pi * (s / (r * 5.2) + a / 4); ab = np.ones(m)
        if deshil: ab = 1 + 1.9 * np.clip((s - (s[-1] - 1.3)) / 1.3, 0, 1) ** 1.6
        c = P + (N * np.cos(f)[:, None] + B * np.sin(f)[:, None]) * (r * .50 * ab)[:, None]; tc = np.gradient(c, axis=0); tc /= np.linalg.norm(tc, axis=1)[:, None]; n1 = N * np.cos(f)[:, None] + B * np.sin(f)[:, None]; n1 -= tc * (n1 * tc).sum(1)[:, None]; n1 /= np.linalg.norm(n1, axis=1)[:, None]; b1 = np.cross(tc, n1)
        for h in range(9):
            ph = -2 * np.pi * s / (r * 9) + h / 8 * 2 * np.pi + g.normal(0, .2); w = r * (.34 if h < 8 else 0) * ab * (1 + .16 * np.interp(s, np.arange(0, s[-1] + 1, .35), g.normal(size=len(np.arange(0, s[-1] + 1, .35)))))
            Q.append(c + (n1 * np.cos(ph)[:, None] + b1 * np.sin(ph)[:, None]) * w[:, None]); R.append(np.full(m, r * .165) * (1 + .1 * g.normal())); C.append(np.clip(NAR * (1 + .13 * g.normal()) + (0, .02 * g.normal(), 0), 0, 1))
    Pq, F = tubos(np.array(Q), np.array(R), 6); col = np.repeat(np.array(C), m * 6, 0); malla('estambre', Pq, F, LANA, par, col=col)
    n = int(pelo * s[-1]); i = g.integers(2, m - 2, n); an = g.uniform(0, 2 * np.pi, n); d = N[i] * np.cos(an)[:, None] + B[i] * np.sin(an)[:, None]; l = np.minimum(g.gamma(2.2, r * .5, n), r * 2.6)[:, None]; t_ = T[i] * g.choice([-1, 1], n)[:, None]; u = np.linspace(0, 1, 6); z = g.normal(size=(n, 3)) * .45
    q = P[i][:, None] + d[:, None] * r * .72 + (d[:, None] * u[None, :, None] ** 1.2 * .75 + t_[:, None] * u[None, :, None] * 1.0 + z[:, None] * u[None, :, None] ** 2) * l[:, None]; q[..., 2] = np.maximum(q[..., 2], .01) if par is None or True else q[..., 2]
    Pq, F = tubos(q, np.full((n, 6), .0036) * np.linspace(1, .5, 6), 3); malla('pelusa', Pq, F, LANA, par, col=np.repeat(np.clip(NAR * 1.12 + .03 + g.normal(0, .03, (n, 1)), 0, 1), 18, 0))
# ---------- latones, piedra y placas
LATON = mat('laton', (.78, .55, .25), .24, 1, grano=30, gf=.05); PIE = mat('peana', (.60, .585, .55), .42, grano=9, gf=.10, gd=.05); GRAF = mat('grafito', (.045, .047, .05), .55, grano=1.2, gf=.2, gd=.1)
def m_placa(n, w):
    M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; L = t.links.new; ti = t.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(TX / f'{n}.png')); ti.image.colorspace_settings.name = 'Non-Color'; ti.extension = 'CLIP'
    def mix(tipo, a, c): x = t.nodes.new('ShaderNodeMix'); x.data_type = tipo; L(ti.outputs[0], x.inputs[0]); i = {'RGBA': (6, 7), 'FLOAT': (2, 3)}[tipo]; x.inputs[i[0]].default_value = a; x.inputs[i[1]].default_value = c; return x.outputs[2 if tipo == 'RGBA' else 0]
    L(mix('RGBA', (.80, .57, .27, 1), (.012, .011, .010, 1)), b.inputs['Base Color']); L(mix('FLOAT', 1., 0.), b.inputs['Metallic']); L(mix('FLOAT', .36, .6), b.inputs['Roughness'])
    tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.6, 90, 1); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3; no.inputs['Detail'].default_value = 3; L(tc.outputs['UV'], mp.inputs[0]); L(mp.outputs[0], no.inputs['Vector']); b1 = t.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .12; b1.inputs['Distance'].default_value = .01; L(no.outputs[0], b1.inputs['Height'])
    b2 = t.nodes.new('ShaderNodeBump'); b2.invert = True; b2.inputs['Strength'].default_value = .8; b2.inputs['Distance'].default_value = .03; L(ti.outputs[0], b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal']); L(b2.outputs[0], b.inputs['Normal']); return M
def plano(n, w, h, M, par, p=(0, 0, 0)): return malla(n, np.array([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)]) + np.array(p), [(0, 1, 2, 3)], M, par, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], liso=False)
def placa(n, w, h, par, p, inc=-20, tornillos=False):
    e = vac(p, (math.radians(inc), 0, 0), par); caja(n, (w + .3, .45, h + .3), (0, .24, h / 2), LATON, .07, par=e); plano(n, w, h, m_placa(n, w), e, (0, -.002, 0))
    if tornillos:
        for x in (-1, 1):
            for z in (.075, .925): cil('tor', .42, .3, (x * (w / 2 - .95), -.02, z * h), LATON, (math.pi / 2, 0, 0), e, .1); caja('ran', (.62, .05, .09), (x * (w / 2 - .95), -.17, z * h), mat('ran', (.02, .015, .01), .6), 0, (0, .5 + x + z, 0), e)
    return e
def peana(par, x0, x1, y0, y1, alto=100): caja('peana', (x1 - x0, y1 - y0, alto), ((x0 + x1) / 2, (y0 + y1) / 2, -alto / 2), PIE, .22, par=par)
# ---------- 1. pluma mordida
def pluma(par):
    peana(par, -17, 48, -11, 25); tip, cola = np.array((-3.9, 0, 4.4)), np.array((3.3, 0, 17.4)); ax = (cola - tip) / np.linalg.norm(cola - tip); Z = V(ax).to_track_quat('Z', 'Y').to_matrix(); e = vac(tip, Z.to_euler(), par); Zn = np.array(Z)
    cr = bpy.data.materials.new('cristal'); cr.use_nodes = True; I = cr.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (.96, .975, .97, 1); I['Transmission Weight'].default_value = .86; I['IOR'].default_value = 1.47; I['Roughness'].default_value = .045
    k = 96; th = np.arange(k) * 2 * np.pi / k; hexa = .40 / np.maximum.reduce([np.cos((th - j * np.pi / 3 + np.pi) % (2 * np.pi) - np.pi) for j in range(6)]); hexa = np.minimum(hexa, .435)
    zs = [1.5, 1.54, 1.62] + list(np.linspace(1.9, 14.2, 160)) + [14.36, 14.4]; P = []
    for z in zs:
        f = {1.5: .80, 1.54: .93, 14.36: .96, 14.4: .9}.get(z, 1.); P.append(np.stack([np.cos(th) * hexa * f, np.sin(th) * hexa * f, np.full(k, z)], 1))
    nn = len(zs)
    for z in (14.4, 1.5): P.append(np.stack([np.cos(th) * .30, np.sin(th) * .30, np.full(k, z)], 1))  # pared interior
    P = np.vstack(P); f = np.vstack([rejilla(k, nn, True), [((nn - 1) * k + i, (nn - 1) * k + (i + 1) % k, nn * k + (i + 1) % k, nn * k + i) for i in range(k)], [(nn * k + i, nn * k + (i + 1) % k, (nn + 1) * k + (i + 1) % k, (nn + 1) * k + i) for i in range(k)], [((nn + 1) * k + i, (nn + 1) * k + (i + 1) % k, (i + 1) % k, i) for i in range(k)]]); malla('barril', P, f, cr, e)
    AZ = mat('azul', (.006, .045, .42), .22, coat=.35, sss=.12); TI = mat('tinta', (.004, .012, .10), .25, coat=.5); TV = mat('tubito', (.80, .83, .82), .3); BR = mat('punta', (.80, .62, .34), .2, 1)
    cil('t1', .15, 6.4, (0, 0, 4.9), TI, par=e, bev=0); cil('t2', .152, 5.4, (0, 0, 10.8), TV, par=e, bev=0)
    def torno(n, pf, M): P = np.vstack([np.stack([np.cos(th) * r, np.sin(th) * r, np.full(k, z)], 1) for r, z in pf]); return malla(n, P, rejilla(k, len(pf), True), M, e)
    torno('cono', [(.41, 1.72), (.415, 1.5), (.40, 1.44), (.33, 1.1), (.25, .78), (.20, .62), (.17, .60), (.12, .6)], AZ); torno('nib', [(.13, .66), (.128, .42), (.10, .30), (.062, .10), (.050, .04), (.03, .005), (.001, 0)], BR)
    # tapa mordida: rejilla fina con marcas de dientes
    nu, nv = 420, 620; a = np.arange(nu) * 2 * np.pi / nu; z = np.linspace(0, 1, nv); pf = np.array([(.50, 0), (.525, .03), (.53, .08), (.525, 1.2), (.515, 3.4), (.50, 4.6), (.485, 5.0), (.44, 5.18), (.34, 5.27), (.20, 5.30), (.001, 5.30)]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pf, axis=0).T))]; r_, z_ = np.interp(z * d[-1], d, pf[:, 0]), np.interp(z * d[-1], d, pf[:, 1])
    A, ZZ = np.meshgrid(a, z_); RR = np.repeat(r_[:, None], nu, 1); g = np.random.default_rng(21); D = np.zeros_like(A); bl = np.zeros_like(A)
    for q in range(46):
        lado = q % 2 * np.pi - .55; z0 = 5.0 - abs(g.gamma(1.6, .62)); a0 = lado + g.normal(0, .42); la, lz, h, gi = g.uniform(.12, .24), g.uniform(.055, .11), g.uniform(.05, .115), g.normal(0, .5); da = ((A - a0 + np.pi) % (2 * np.pi) - np.pi) * .5; dz = ZZ - z0; x, y = da * np.cos(gi) + dz * np.sin(gi), -da * np.sin(gi) + dz * np.cos(gi); e2 = (x / la) ** 2 + (y / lz) ** 2; D += -h * np.exp(-e2) + h * .42 * np.exp(-(np.sqrt(e2) - 1.55) ** 2 / .22); bl += h * 9 * np.exp(-e2 * .8)
    D *= np.clip((RR - .1) / .3, 0, 1); D = np.maximum(D, -.2); w = np.clip((ZZ - 2.6) / 2.2, 0, 1) ** 1.3; RR = np.maximum(RR + D, .001); X, Y = RR * np.cos(A), RR * np.sin(A); c, s_ = np.cos(-.55), np.sin(-.55); U, W_ = X * c + Y * s_, -X * s_ + Y * c; U *= 1 - .24 * w; W_ *= 1 + .13 * w; X, Y = U * c - W_ * s_, U * s_ + W_ * c; X += .10 * w ** 2; bl = np.clip(bl, 0, 1) * w
    col = np.array((.006, .045, .42)) * (1 - bl[..., None] * .62) + np.array((.30, .46, .80)) * bl[..., None] * .62; AT = mat('tapa', (0, 0, 0), .23, coat=.3, sss=.12, attr='col', grano=14, gf=.06); ec = vac((0, 0, 11.0), (0, 0, 2.2), e)
    malla('tapa', np.stack([X, Y, ZZ], 2).reshape(-1, 3), rejilla(nu, nv, True), AT, ec, col=col.reshape(-1, 3))
    # clip de la tapa, torcido
    n = 60; t = np.linspace(0, 1, n); cx = .50 + .20 * np.minimum(1, t * 9) ** .7 + .22 * t ** 3; cz = 4.95 - 3.9 * t; cy = .16 * t ** 2.2 + .03 * np.sin(9 * t); an = .19 * (1 - .35 * t) * np.where(t > .93, np.sqrt(np.maximum(1 - ((t - .93) / .072) ** 2, .02)), 1); gr = .062; sec = np.array([(-1, -.6), (-.85, -1), (.85, -1), (1, -.6), (1, .6), (.85, 1), (-.85, 1), (-1, .6)]); mo = -.06 * np.exp(-((t - .72) / .035) ** 2) - .05 * np.exp(-((t - .86) / .03) ** 2) - .04 * np.exp(-((t - .55) / .03) ** 2)
    P = np.array([(cx[i] + mo[i] + v * gr, cy[i] + u * an[i], cz[i]) for i in range(n) for u, v in sec]); o = malla('clip', P, rejilla(8, n, True), AZ, ec); x = o.modifiers.new('s', 'SUBSURF'); x.levels = x.render_levels = 2
    # soporte de laton
    for q in (3.4, 9.1):
        p = tip + ax * q; cil('aro', .56, .22, (0, 0, q), LATON, par=e, bev=.05); tubo('varilla', [p + (0, .5, 0), p + (0, 1.6, -.1), (p[0], 2.6, p[2] - 1.0), (p[0], 2.7, p[2] * .5), (p[0], 2.7, .3)], .13, LATON, par)
    caja('base', (9.5, 2.6, .5), (-1.0, 2.7, .25), LATON, .1, par=par)
    # estambre: vueltas, nudo, caida y recorrido hasta la lazada vacia
    r = .165; q0 = 10.35; W = lambda p: np.asarray(p) @ Zn.T + tip; f = np.linspace(0, 5.3 * 2 * np.pi, 90); v = np.stack([np.cos(f) * (.435 + r * .9), np.sin(f) * (.435 + r * .9), q0 - .75 + f / 2 / np.pi * .27], 1)
    u = np.linspace(.55, 2 * np.pi - .5, 26); nd = np.stack([.72 + .20 * (np.cos(3 * u)), -.30 + .33 * (np.sin(u) + 1.5 * np.sin(2 * u)) * .62, q0 + .1 + .33 * (np.cos(u) - 1.5 * np.cos(2 * u)) * .62], 1); ini = W(np.vstack([v, nd])); k0 = ini[-1]
    caida = [k0 + (.35, -.25, -.7), k0 + (.9, -.1, -2.6), k0 + (1.5, .3, -5.6), k0 + (2.2, .6, -8.8), (5.2, .9, 2.2), (6.0, .8, .55), (7.4, .2, r), (9.6, -.9, r), (12.4, .3, r), (15, 2.1, r), (18, 1.5, r), (20.6, -.8, r), (23.4, -1.3, r), (26.2, .5, r), (28.6, 1.1, r), (30.4, .2, r)]
    n0 = np.array((31.2, 0, r + .22)); u = np.linspace(.6, 2 * np.pi - .55, 24); nu2 = n0 + np.stack([.42 * (np.sin(u) + 1.6 * np.sin(2 * u)) * .62, .42 * (np.cos(u) - 1.6 * np.cos(2 * u)) * .62, .22 * np.sin(3 * u)], 1)
    laz = [(32.6, -.9, r + .05), (34.4, -2.5, r), (37.0, -3.3, r), (39.7, -2.6, r), (41.0, -.4, r), (40.3, 2.0, r), (38.0, 3.1, r), (35.2, 2.6, r), (33.1, 1.3, r), (32.0, .5, r + .1), (31.4, .1, r + .55), (30.7, -.7, r + .5), (30.6, -1.7, r + .1), (31.3, -2.8, r), (32.1, -3.4, r)]
    estambre(spl(np.vstack([ini, caida, nu2, laz]), .035, .02), r, par, 3, deshil=True)
    c0 = W([(.72, -.35, q0 + .1)])[0]; estambre(spl([c0, c0 + (-.35, -.55, -.25), c0 + (-.75, -.75, -1.0), c0 + (-.8, -.7, -1.9), c0 + (-1.05, -.6, -2.6)], .035), r, par, 9, deshil=True)
    CA = mat('cartela', (.9, .88, .84), .7, img=TX / 'cartela.png'); e2 = vac((36.4, 6.2, 0), (math.radians(-24), 0, math.radians(3)), par); caja('cart', (9.6, .16, 5.76), (0, .085, 2.88), mat('carton', (.86, .84, .79), .7), .01, par=e2); plano('ct', 9.6, 5.76, CA, e2)
    placa('p1', 13, 4.33, par, (-1.0, -5.2, .15), -24)
# ---------- 2. libreta
def libreta(par):
    peana(par, -23, 23, -13, 28); inc = math.radians(-32); e = vac((0, -1.2, 6.2), (inc, 0, 0), par); PA = mat('papel', (.86, .84, .77), .75); HO = mat('hoja', (1, 1, 1), .72, img=TX / 'hoja.png'); CT = mat('pasta', (.10, .13, .17), .6, grano=10, gf=.3); g = np.random.default_rng(4)
    caja('pasta', (16.6, .22, 21.7), (.15, 2.0, 10.5), CT, .06, par=e)
    n = 44
    for i in range(16):
        x, z = np.meshgrid(np.linspace(-8, 8, n), np.linspace(0, 21, n)); y = 1.85 - i * .108; t = i / 15; dx, dz = g.normal(0, .07, 2) * (i < 15); esq = np.clip((x + 8) / 16 - z / 21 * .55 - .52, 0, 1); lev = -(1.5 + 1.6 * t) * esq ** 2 * (2.1 + .5 * g.normal()) - .10 * t * np.sin(z * .32 + .6) * ((x + 8) / 16) - .12 * t * ((x + 8) / 16) ** 2; P = np.stack([x + dx - .9 * esq ** 2, y + lev, z + dz + .7 * esq ** 2], 2).reshape(-1, 3); o = malla(f'h{i}', P, rejilla(n, n), HO if i == 15 else PA, e, uv=np.stack([(x + 8) / 16, z / 21], 2).reshape(-1, 2)); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .016; so.offset = 1
    ne = mat('hoyo', (.02, .02, .02), .9); AL = mat('alambre', (.30, .31, .33), .22, 1); Q = []
    for i in range(27):
        z = 1.1 + i * .72; cil('hy', .13, .02, (-7.45, .215, z), ne, (math.pi / 2, 0, 0), e, 0, 20); u = np.linspace(-2.75, 2.75, 40)
        for dz in (-.085, .085): Q.append(np.stack([-8.05 - .72 * np.cos(u) * 1., 1.02 - 1.05 * np.sin(u), z + dz + .05 * u], 1))
    P, F = tubos(np.array(Q), np.full((len(Q), 40), .05), 8); malla('espiral', P, F, AL, e)
    for x in (-5, 5): tubo('atril', [(x, -3.7, 6.6), (x, -3.6, 5.4), (x, -3.0, 5.0), (x, .4, 4.75), (x, 4.6, 4.4), (x, 5.6, 2.8), (x, 5.8, .3)], .16, LATON, par); tubo('at2', [(x, .3, 4.8), (x, 3.0, 9.5), (x, 8.6, 18.5)], .14, LATON, par); tubo('at3', [(x, 8.4, 18.2), (x, 11.0, 9), (x, 12.6, .3)], .14, LATON, par)
    caja('bl', (13, 10.5, .5), (0, 8.6, .25), LATON, .1, par=par); placa('p2', 14.5, 4.26, par, (0, -9.4, .15), -24)
# ---------- 3. servilleta en marco dorado
def recado(par):
    peana(par, -24, 24, -14, 26); e = vac((0, 1.5, 4.2), (math.radians(-9), 0, 0), par); AW, AH, B = 19.6, 21.4, 6.2  # vano y ancho de la moldura
    LI = mat('lino', (.80, .76, .67), .9, grano=60, gf=.25); caja('lino', (AW + 1, .3, AH + 1), (0, .9, B + AH / 2), LI, 0, par=e)
    pf = np.array([(0, .35), (.12, -.05), (.42, -.28), (.62, -.10), (.75, .10), (1.0, .05), (1.5, -.30), (2.2, -.95), (3.0, -1.55), (3.7, -1.75), (4.3, -1.60), (4.6, -1.15), (4.75, -1.35), (5.0, -1.95), (5.4, -2.2), (5.8, -2.0), (6.05, -1.4), (6.2, .2), (6.2, 1.2)])
    from scipy.interpolate import PchipInterpolator as pc
    nw = 230; d = np.r_[0, np.cumsum(np.hypot(*np.diff(pf, axis=0).T))]; w = np.linspace(0, d[-1], nw); a_, y_ = pc(d, pf[:, 0])(w), pc(d, pf[:, 1])(w); OA = mat('oro', (.88, .60, .22), .26, 1, attr='col', grano=5, gf=.12, gd=.03)
    def hoja(s, a, L):  # acantos repetidos: relieve sobre la moldura (s a lo largo, a a lo ancho)
        k = np.round(s / L); x = (s - k * L) / (L / 2); y = (a - .9) / 3.5; h = np.zeros_like(s); m = (y > 0) & (y < 1); an = .92 * np.sin(np.pi * np.clip(y, 0, 1) ** .75) ** .8; b = np.clip(1 - np.abs(x) / np.maximum(an, .05), 0, 1); gajo = .62 + .38 * np.cos((np.abs(x) * 7.5 - y * 9.0)); h = np.where(m, (b ** .5) * gajo * .42 + .22 * np.exp(-(x / .10) ** 2) * m, 0); return h
    def lado(L, giro, cx, cz):
        ns = int((L + 2 * B) * 22); u = np.linspace(-1, 1, ns); U, A = np.meshgrid(u, a_); Y = np.repeat(y_[:, None], ns, 1); X = U * (L / 2 + A); n = max(3, round((L + 2 * B) / 3.4)); n += 1 - n % 2; LL = (L + 2 * B) / n; dist = (L / 2 + A) - np.abs(X)
        h = hoja(X, A, LL) * np.clip(dist / .5, 0, 1); q = np.round(X / .62) * .62; cu = np.maximum(1 - ((X - q) / .29) ** 2 - ((A - .42) / .30) ** 2, 0) ** .5 * .22; q = np.round(X / 1.24) * 1.24; ov = np.maximum(1 - ((X - q) / .48) ** 2 - ((A - 5.4) / .40) ** 2, 0) ** .5 * .28
        Rg = np.hypot(L / 2 + 3.1 - np.abs(X), A - 3.1); an = np.arctan2(A - 3.1, L / 2 + 3.1 - np.abs(X)); ro = np.where(Rg < 2.5, .55 * np.maximum(1 - (Rg / 2.5) ** 2, 0) ** .6 * (.70 + .30 * np.cos(8 * an + 0 * Rg)) + .45 * np.maximum(1 - (Rg / .62) ** 2, 0) ** .5, 0); ro = np.where((Rg < 2.5) & (Rg > .62) & (Rg < .80), ro * .35, ro); h = np.where(Rg < 2.5, ro + h * .0, h); H = h + cu + ov + .012 * rg.normal(size=h.shape)
        gm = np.stack(np.gradient(H), 0); lap = np.gradient(gm[0], axis=0) + np.gradient(gm[1], axis=1)
        from scipy.ndimage import gaussian_filter as gf
        cv = np.clip(gf(H, 4) - H, -.05, .12) / .12; col = np.array((.90, .60, .21)) * (1 - .72 * np.clip(cv, 0, 1)[..., None]) + np.array((.03, .015, .006)) * np.clip(cv, 0, 1)[..., None]; P = np.stack([X, Y - H, -A - 0], 2).reshape(-1, 3)
        o = malla('moldura', P, rejilla(ns, nw), OA, e, col=col.reshape(-1, 3)); o.rotation_euler = (0, giro, 0); o.location = (cx, 0, cz)
    cz = B + AH / 2; lado(AW, 0, 0, B); lado(AW, math.pi, 0, B + AH); lado(AH, math.pi / 2, -AW / 2, cz); lado(AH, -math.pi / 2, AW / 2, cz)
    N = 340; x, z = np.meshgrid(np.linspace(0, 1, N), np.linspace(0, 1, N)); g = np.random.default_rng(6); from scipy.ndimage import gaussian_filter as gf; ru = lambda s: (lambda a: a / a.std())(gf(g.normal(size=(N, N)), s)); y = np.zeros((N, N))
    y += .16 * np.abs(x - .5) ** 1. * 2 * -1 + .10 * np.exp(-np.abs(x - .5) / .010) * -1 + .11 * np.exp(-np.abs(z - .5) / .010) - .20 * np.abs(z - .5) - .055 * ru(26) - .018 * ru(9) - .05 * np.abs(ru(20)) ** .5
    for q in range(7): an, c0 = g.uniform(0, np.pi), g.uniform(.2, .8, 2); dd = (x - c0[0]) * np.sin(an) - (z - c0[1]) * np.cos(an); y -= .045 * np.exp(-np.abs(dd) / .008) * np.exp(-((x - c0[0]) ** 2 + (z - c0[1]) ** 2) / .03)
    es = np.clip(.10 - (1 - x) - (1 - z) + .06, 0, 1); y -= es * 6 * np.clip(es, 0, .1); SV = mat('servilleta', (1, 1, 1), .92, img=TX / 'servilleta.png', sss=.0); t = SV.node_tree; ti = t.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(TX / 'relieve.png')); ti.image.colorspace_settings.name = 'Non-Color'; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .03; t.links.new(ti.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], t.nodes['Principled BSDF'].inputs['Normal'])
    s = 16.3; o = malla('servilleta', np.stack([(x - .5) * s, .42 + y * .9, (z - .5) * s], 2).reshape(-1, 3), rejilla(N, N), SV, e, uv=np.stack([x, z], 2).reshape(-1, 2)); o.location = (0, 0, cz); o.rotation_euler = (0, math.radians(2.2), 0)
    for q in (-1, 1): tubo('ata', [(q * 9, -5.2, 6.2), (q * 9, -5.0, 4.6), (q * 9, -4.2, 4.0), (q * 9, 0, 3.9), (q * 9, 5.5, 3.4), (q * 9, 6.4, .3)], .24, LATON, par)
    caja('bl', (24, 8, .6), (0, 4.6, .3), LATON, .12, par=par); placa('p3', 14.5, 4.26, par, (0, -10.4, .15), -24)
# ---------- 4. vitrina vacia
def vitrina(par, hoja=True):
    peana(par, -23, 23, -20, 20); caja('charola', (42, 36, 1.2), (0, 0, .6), mat('neg', (.03, .031, .033), .5), .15, par=par); n = 460; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); hx, hy = 15.5, 14.0; g = np.random.default_rng(2); from scipy.ndimage import gaussian_filter as gf; ru = lambda s: (lambda a: a / a.std())(gf(g.normal(size=(n, n)), s))
    pu = lambda t: np.clip(1 - np.abs(t) ** 3.2, 0, 1) ** .42
    z = 4.6 * pu(u) * pu(v); a = math.radians(-7); X, Y = u * hx * (1 - .05 * (1 - v ** 2)), v * hy * (1 - .05 * (1 - u ** 2)); xr, yr = X * math.cos(a) + Y * math.sin(a) - .2, -X * math.sin(a) + Y * math.cos(a) - .1; qx, qy = np.abs(xr) - 7.9 + .5, np.abs(yr) - 10.3 + .5; sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - .5
    z -= 1.75 / (1 + np.exp(sd / .22)) * (1 + .05 * ru(26)) + .22 * np.exp(-((sd - .75) / .5) ** 2); an = np.arctan2(yr, xr); z += .10 * np.exp(-np.abs(sd - 1.0) / 1.3) * np.sin(an * 21 + 1.5 * ru(30)) * (sd > 0); z += .035 * ru(12) + .02 * ru(5) * (z > .5)
    for i in range(27): z -= .22 * np.exp(-(((xr + 7.35) / .30) ** 2 + ((yr + 9.4 - i * .72) / .13) ** 2))
    z = np.maximum(z, 0) + 1.2; TE = mat('terciopelo', (.56, .50, .42), .85, sheen=.5, grano=26, gf=.12, gd=.03); malla('cojin', np.stack([X, Y, z], 2).reshape(-1, 3), rejilla(n, n), TE, par)
    b = [(X[i, j], Y[i, j], 1.75) for i, j in [(0, k) for k in range(0, n, 12)] + [(k, n - 1) for k in range(0, n, 12)] + [(n - 1, n - 1 - k) for k in range(0, n, 12)] + [(n - 1 - k, 0) for k in range(0, n, 12)]]; b.append(b[0]); tubo('cordon', b, .34, LATON, par, .1)
    if 1:
        M = bpy.data.materials.new('vidrio'); M.use_nodes = True; t = M.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.975, .99, .985, 1); gl = t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = t.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.35; mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(fr.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); CV = mat('canto', (.42, .62, .56), .15, coat=1); h = 30
        for p, r in (((0, -17.6, 1.2), 0), ((0, 17.6, 1.2), 0)): hoja and plano('vd', 41, h, M, par, p)
        for q in (-1, 1): o = plano('vd', 35.2, h, M, par); o.location = (q * 20.5, 0, 1.2); o.rotation_euler = (0, 0, math.pi / 2)
        malla('vt', [(-20.5, -17.6, h + 1.2), (20.5, -17.6, h + 1.2), (20.5, 17.6, h + 1.2), (-20.5, 17.6, h + 1.2)], [(0, 1, 2, 3)], M, par)
        for x in (-20.5, 20.5):
            for y in (-17.6, 17.6): caja('cv', (.22, .22, h), (x, y, 1.2 + h / 2), CV, .03, par=par)
        for y in (-17.6, 17.6): caja('cv', (41, .22, .22), (0, y, h + 1.2), CV, .03, par=par)
        for x in (-20.5, 20.5): caja('cv', (.22, 35.2, .22), (x, 0, h + 1.2), CV, .03, par=par)
    placa('p4', 30, 17, par, (0, -20.55, -22), 0, True)  # el logo oficial entra en reel.py, sin tocarlo
# ---------- luces
def mira(o, q): o.rotation_euler = (V(q) - o.location).to_track_quat('-Z', 'Y').to_euler()
def foco(p, q, W, ang, r, c=(1, .93, .84), sua=.35, par=None): l = bpy.data.lights.new('f', 'SPOT'); l.energy = W * 1e4; l.spot_size = math.radians(ang); l.spot_blend = sua; l.shadow_soft_size = r; l.color = c; o = bpy.data.objects.new('f', l); COL.objects.link(o); o.location = p; mira(o, q); o.parent = par; return o
def panel(p, q, W, a, b, c=(1, .97, .93), par=None): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = a, b; l.energy = W * 1e4; l.color = c; o = bpy.data.objects.new('a', l); COL.objects.link(o); o.location = p; mira(o, q); o.parent = par; o.visible_camera = False; return o
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; bg = S.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.75, .85, 1, 1)
def sala(wy=130, letras=False):
    MU = mat('muro', (.115, .118, .124), .75, grano=.25, gf=.25, gd=.6); PI = mat('piso', (.06, .062, .066), .16, grano=.05, gf=.05, gd=.5); malla('muro', [(-900, wy, -100), (900, wy, -100), (900, wy, 500), (-900, wy, 500)], [(0, 1, 2, 3)], MU, liso=False); malla('piso', [(-900, -900, -100), (900, -900, -100), (900, wy, -100), (-900, wy, -100)], [(0, 1, 2, 3)], PI, liso=False)
k = {'pluma': 1, 'mordida': 1, 'hilo': 1, 'vacia': 1, 'libreta': 2, 'renglon': 2, 'firmas': 2, 'marco': 3, 'recado': 3, 'expertos': 3, 'sala': 0, 'cojin': 4, 'placa': 4}[TOMA]; bg.inputs[1].default_value = .10; R0 = vac()
G = 0 if LUZ == 'tenue' else 1
if k == 1:
    pluma(R0); sala()
    foco((-46, -58, 95), (2, 0, 9), 34, 24, 3); panel((52, 34, 46), (2, 0, 10), 14, 14, 60, (.86, .93, 1)); panel((-58, 30, 30), (0, 0, 10), 9, 8, 60, (1, .9, .78)); foco((84, 26, 46), (34, 0, 0), 17, 34, 2.5); panel((-30, -120, 90), (4, 0, 4), 3.2, 60, 40); foco((-30, 60, 150), (2, 130, 14), 95, 62, 8, (1, .95, .88), 1); foco((60, 40, 170), (50, 130, 10), 20, 70, 10, sua=1)
if k == 2:
    libreta(R0); sala(); f = .9 if G else .10
    foco((-50, -70, 100), (0, 2, 12), 52 * f, 24, 3.5); panel((50, 26, 50), (0, 2, 14), 9 * (f if not G else 1), 12, 60, (.86, .93, 1)); panel((-56, 24, 30), (0, 2, 12), 6, 8, 60, (1, .9, .78)); panel((-30, -130, 90), (0, 0, 8), 3 * (f if not G else 1), 120, 60); foco((-30, 50, 160), (0, 130, 25), 60, 66, 10, sua=1)
if k == 3:
    recado(R0); sala(70 if TOMA == 'expertos' else 110)
    foco((-78, -62, 105), (0, 0, 20), 56, 25, 3); panel((70, -50, 60), (0, 0, 20), 8, 20, 80, (1, .95, .88)); panel((-75, -20, 40), (0, 0, 20), 9, 10, 80, (1, .88, .72)); panel((-30, -150, 100), (0, 0, 14), 3.5, 60, 40)
    if TOMA == 'expertos': foco((0, -230, 90), (0, 70, 45), 95 if G else 0, 50, 5, (1, .95, .88), .6)
    else: foco((-60, 20, 170), (0, 110, 45), 26, 80, 10, sua=1)
if k == 4:
    vitrina(R0, TOMA != 'placa'); sala(); foco((-78, 34, 72), (0, 0, 3), 46, 32, 2.5); panel((60, 40, 30), (0, 0, 4), 5, 12, 50, (.86, .93, 1)); panel((-20, -150, 60), (0, -20, -14), 11 if TOMA == 'placa' else 3, 60, 40); foco((-45, -120, 75), (0, -20, -16), 40, 30, 4); foco((-60, 40, 170), (0, 130, 25), 22, 70, 10, sua=1)
if k == 0:
    sala(520, True); PZ = {1: (-50, 330), 2: (-85, 140), 3: (95, 150), 4: (20, 0)}; q = {1: pluma, 2: libreta, 3: recado, 4: vitrina}
    for i, (x, y) in PZ.items():
        e = vac((x - (15.5 if i == 1 else 0), y, 0)); q[i](e)
        if LUZ in ('llena', f'p{i}'): foco((x - 45, y - 75, 185), (x, y, 0), 190, 26, 5); foco((x + 35, y + 30, 190), (x, y, 6), 60, 30, 5, (.9, .95, 1)); panel((x, y - 130, 120), (x, y, 0), 12, 80, 40)
    if LUZ in ('llena', 'p1'):
        M = bpy.data.materials.new('lm'); M.use_nodes = True; t = M.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.85, .83, .79, 1); ti = t.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(str(TX / 'muro.png')); ti.image.colorspace_settings.name = 'Non-Color'; t.links.new(ti.outputs[0], b.inputs['Alpha']); plano('letras', 200, 60, M, None, (0, 519.4, 95))
        foco((0, 250, 260), (0, 520, 110), 420, 60, 20, sua=1)
    if LUZ not in ('llena', 'p4'): bg.inputs[1].default_value = 0
    else: bg.inputs[1].default_value = .05
# ---------- dibujo
S.render.engine = 'CYCLES'; c = S.cycles; c.samples = int(K.get('n', 64)); c.use_adaptive_sampling = True; c.adaptive_threshold = .035; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 10; c.glossy_bounces = 4; c.diffuse_bounces = 3; c.transmission_bounces = 10; c.transparent_max_bounces = 16; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.use_light_tree = True; S.render.use_persistent_data = True
S.render.threads_mode = 'FIXED'; S.render.threads = int(K.get('hilos', 2)); S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.resolution_percentage = int(K.get('esc', 100)); S.view_settings.view_transform = 'Raw'
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); COL.objects.link(co); S.camera = co; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.clip_start = 1; cd.clip_end = 3000
VL = bpy.context.view_layer; DOF = {'pluma': 9, 'mordida': 14, 'hilo': 12, 'vacia': 14, 'libreta': 9, 'renglon': 14, 'firmas': 20, 'marco': 9, 'recado': 16, 'expertos': 14, 'sala': 16, 'cojin': 14, 'placa': 16}[TOMA]
DEC = K.get('dec', '.3f')  # dec=.5f para cuadros dibujados uno por uno
for u in [float(x) for x in K.get('us', '0,.5,1').split(',')]:
    p, q, f = cam(TOMA, u); co.location = p; r, up, fw = ejes(p, q); co.rotation_euler = Matrix((r, up, -fw)).transposed().to_euler(); cd.lens = 36 * f / 1080; S.render.image_settings.media_type = 'IMAGE'; im = S.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.color_mode = 'RGB'; im.exr_codec = 'DWAA'; nm = f'{TOMA}{K.get("suf", "")}_{u:{DEC}}'
    cd.dof.use_dof = True; cd.dof.aperture_fstop = DOF * .1; cd.dof.focus_distance = float(np.linalg.norm(q - p)) if TOMA not in ('sala',) else float(np.linalg.norm(p)); c.samples = int(K.get('n', 64)); c.use_denoising = True; c.use_adaptive_sampling = True; VL.use_pass_position = False
    if not (SAL / f'{nm}.exr').exists() or 'rehaz' in K: S.render.filepath = str(SAL / f'{nm}.exr'); bpy.ops.render.render(write_still=True)
    if K.get('pos') == '1' and not (SAL / f'{TOMA}_{u:{DEC}}_pos.exr').exists():
        cd.dof.use_dof = False; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; VL.use_pass_position = True; vds = [o for o in bpy.data.objects if o.name[:2] in ('vd', 'vt')]; [setattr(o, 'hide_render', True) for o in vds]; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; im.exr_codec = 'ZIP'; S.render.filepath = str(SAL / f'{TOMA}_{u:{DEC}}_pos.exr'); bpy.ops.render.render(write_still=True); [setattr(o, 'hide_render', False) for o in vds]
    print('listo', nm, flush=True)
