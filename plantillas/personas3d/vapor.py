"""Vapor simulado: fluido incompresible 3D (adveccion MacCormack, flotacion, vorticidad, presion por FFT) hecho con numpy, porque
el Mantaflow del paquete bpy truena. Sale de la charola y de la boca del horno, y rodea el torso de la cocinera.
python vapor.py <p3d> <carpeta>  -> v_0001.vdb ... (densidad) que toma2.py carga como volumen."""
import sys, time, os, threading, warnings; sys.path.insert(0, __file__.rsplit('/', 1)[0]); P3, CA = sys.argv[1:3]; sys.argv = [sys.argv[0], P3, 'b', 'vapor']
import bpy; sys.path.append(os.path.join(os.path.dirname(bpy.utils.resource_path("LOCAL")), f"{bpy.app.version[0]}.{bpy.app.version[1]}/python/lib/python3.13/site-packages"))
import toma2 as T, numpy as np, scipy.fft as sf, openvdb as vdb; from scipy.ndimage import map_coordinates as mc; from concurrent.futures import ThreadPoolExecutor as TP
os.makedirs(CA, exist_ok=True); h = .0155; O = np.array([-.66, -1.00, .90]); NN = np.array([84, 104, 104]); PREV = 24; SUBP = 2; dt = 1 / 30 / SUBP; I = np.stack(np.meshgrid(*[np.arange(n, dtype=np.float32) for n in NN], indexing='ij')); X = O[:, None, None, None] + I * h; U = np.zeros((3, *NN), np.float32); D = np.zeros(NN, np.float32); Te = D.copy(); pool = TP(4); g = np.random.default_rng(1)
k = [np.fft.fftfreq(n) for n in NN[:2]] + [np.fft.rfftfreq(NN[2])]; K2 = sum((2 - 2 * np.cos(2 * np.pi * q)).reshape([-1 if a == b else 1 for b in range(3)]) for a, q in enumerate(k)); K2[0, 0, 0] = 1
orilla = np.ones(NN, np.float32)
for a in range(3):
    n = NN[a]; f = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 6, 0, 1); f = np.maximum(f, 0 if a != 2 else (np.arange(n) < 6) * 1.); orilla *= f.reshape([-1 if a == b else 1 for b in range(3)]).astype(np.float32)
def trae(F, P): return np.stack(list(pool.map(lambda f: mc(f, P, order=1, mode='constant', prefilter=False), F)))
def advecta(F, U):
    P = I - U * dt / h; A = trae(F, P); B = trae(A, I + U * dt / h); C = A + .5 * (F - B); lo = np.minimum(np.minimum(A, trae(F, np.floor(P))), trae(F, np.ceil(P))); hi = np.maximum(np.maximum(A, trae(F, np.floor(P))), trae(F, np.ceil(P))); return np.clip(C, lo, hi)
def rot(U): d = lambda f, a: (np.roll(f, -1, a) - np.roll(f, 1, a)) * .5; return np.stack([d(U[2], 1) - d(U[1], 2), d(U[0], 2) - d(U[2], 0), d(U[1], 0) - d(U[0], 1)])
def ruido(t, s, sem):
    r = np.random.default_rng(sem); f = 0
    for _ in range(7): w = r.normal(0, 1, 3) * s; f = f + np.sin(np.tensordot(w, X, 1) + r.uniform(0, 6.3) + t * r.uniform(1.5, 5))
    return (f / 3).astype(np.float32)
t0 = time.time()
for i in range(-PREV, T.N + 1):
    t = max(i - 1, 0) / 30; M = np.array(T.charola_mat(t)); Mi = np.linalg.inv(M); L = np.tensordot(Mi[:3, :3], X, 1) + Mi[:3, 3][:, None, None, None]; charola = (abs(L[0]) < .20) & (abs(L[1]) < .135) & (abs(L[2] - .065) < .022); boca = (abs(X[0]) < .33) & (abs(X[1] + .66) < .03) & (X[2] > 1.06) & (X[2] < 1.25)
    lean = T.kf(t, (0, -.30), (.5, -.30), (1.7, -.06), (3.8, .02)); cy = .02 + lean * np.clip((X[2] - 1.0) / .5, 0, 1.3); solido = ((X[0] / .19) ** 2 + ((X[1] - cy) / .13) ** 2 < 1) & (X[2] < 1.42) | ((X[0] ** 2 + (X[1] - cy + .01) ** 2 + (X[2] - 1.60 + abs(lean) * .35) ** 2) < .105 ** 2) | ((abs(X[0]) < .48) & (X[1] < -.68) & (X[2] > 1.25) & (X[2] < 1.35))
    for s in range(SUBP):
        q = t + s * dt; n1 = np.clip(ruido(q, 26, 3) + .25, 0, 1.4); n2 = np.clip(ruido(q, 20, 5) + .15, 0, 1.4); b = float(T.kf(t, (0, 1.1), (.9, 1.0), (2.2, .25), (4, .10))); D += (charola * n1 * 7.0 + boca * n2 * 9 * b) * dt; Te += (charola * n1 * 8 + boca * n2 * 8 * b) * dt; U[1] += boca * n2 * b * 9 * dt
        U[2] += dt * (5.2 * np.clip(Te, 0, 1.2)); W = rot(U) / h; m = np.sqrt((W ** 2).sum(0)) + 1e-5; G = np.stack([(np.roll(m, -1, a) - np.roll(m, 1, a)) for a in range(3)]); G /= np.sqrt((G ** 2).sum(0)) + 1e-5; U += dt * .28 * h * np.cross(G, W, axis=0) * 14
        U += dt * .55 * np.stack([ruido(q, 9, 11), ruido(q, 9, 12), 0 * D]) * (D > .01)
        U *= orilla; U[:, solido] = 0; div = sum(U[a] - np.roll(U[a], 1, a) for a in range(3)); p = sf.irfftn(-sf.rfftn(div, workers=4) / K2, s=tuple(NN), workers=4).astype(np.float32); U -= np.stack([np.roll(p, -1, a) - p for a in range(3)]); U[:, solido] *= .2
        F = advecta(np.concatenate([U, D[None], Te[None]]), U); U = F[:3] * .996; D = np.clip(F[3], 0, None) * np.exp(-dt * 1.05) * np.maximum(orilla, .9); Te = F[4] * np.exp(-dt * 1.5); D[solido] *= .85
    if i >= 1:
        gr = vdb.FloatGrid(); gr.copyFromArray(np.where(D > .004, D, 0), tolerance=.002); gr.name = 'density'; gr.transform = vdb.createLinearTransform([[h, 0, 0, 0], [0, h, 0, 0], [0, 0, h, 0], [*O.tolist(), 1]]); vdb.write(f'{CA}/v_{i:04d}.vdb', grids=[gr])
    if i in (-20, 1, 60, 114): print(i, round(time.time() - t0), 's dens max', D.max().round(2), 'vel', np.abs(U).max().round(2), flush=True); np.save(f'{CA}/d{i}.npy', D.max(0))
