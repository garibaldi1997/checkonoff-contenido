"""Reloj de pared (Poly Haven, CC0) puesto a la hora pedida y sin marca en la caratula."""
from cocina import *
def reloj(P3, h, m, pos=(.98, 1.95, 1.90), ancho=.34, seg=130):
    N = trae(f'{P3}/ph', 'wall_clock', pos, ancho=ancho); bpy.context.view_layer.update(); ce = next(o for o in N if o.name.startswith('wall_clock') and 'hand' not in o.name); W = np.array(ce.matrix_world); c = W[:3, 3]
    for o in N:
        g = {'minute': m * 6 - 57.5, 'hours': (h % 12 + m / 60) * 30 + 54.5, 'second': seg}; k = next((k for k in g if k in o.name), None)
        if k: o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(np.radians(g[k]), 4, 'Y') @ Matrix.Translation(-Vector(c)) @ o.matrix_world
    for im in bpy.data.images:
        if 'wall_clock_diff' in im.filepath + im.name and not im.get('limpio'):
            w, a = im.size; px = np.empty(w * a * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(a, w, 4); y0, y1, x0, x1 = (int(v * w / 600) for v in (600 - 392, 600 - 354, 140, 186)); u = np.linspace(0, 1, y1 - y0)[:, None, None]; r = np.random.default_rng(0); px[y0:y1, x0:x1] = px[y0 - 6:y0 - 1, x0:x1].mean((0, 1)) * (1 - u) + px[y1 + 1:y1 + 6, x0:x1].mean((0, 1)) * u; px[y0:y1, x0:x1, :3] += r.normal(0, .004, (y1 - y0, x1 - x0, 1)); im.pixels.foreach_set(px.ravel()); im.update(); im['limpio'] = 1; im.pack()
    return N
