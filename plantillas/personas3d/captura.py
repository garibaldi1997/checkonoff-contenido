"""Captura CMU (BVH) -> esqueleto Rocketbox ('Bip01 ...'), con IK de brazos y piernas para tocar cosas y que los pies no patinen.
Todo en giros globales D (3x3) respecto a la pose de reposo, en metros, z arriba; el cuerpo mira a -y y su izquierda es +x."""
import bpy, numpy as np, sys, pathlib
from mathutils import Matrix
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 's53b/mie')); from gente import lee_bvh
from scipy.spatial.transform import Rotation as Ro
Q = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
u = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def marco(a, b): a = u(a); c = u(np.cross(a, b)); return np.stack([a, np.cross(c, a), c], 1)
def gira(a, b): return marco(a, b_aux(a, b)) if False else Ro.align_vectors([b], [a])[0].as_matrix()
PARES = {'Pelvis': 'Hips', 'Spine': 'LowerBack', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Neck1', 'Head': 'Head'}
for l, s in (('L', 'Left'), ('R', 'Right')): PARES.update({f'{l} Clavicle': s + 'Shoulder', f'{l} UpperArm': s + 'Arm', f'{l} Forearm': s + 'ForeArm', f'{l} Hand': s + 'Hand', f'{l} Thigh': s + 'UpLeg', f'{l} Calf': s + 'Leg', f'{l} Foot': s + 'Foot'})
def suave(X, k):
    if k < 2: return X
    w = np.hanning(k + 2)[1:-1]; w /= w.sum(); p = np.pad(X, [(k // 2, k - 1 - k // 2)] + [(0, 0)] * (X.ndim - 1), 'edge'); return np.apply_along_axis(lambda c: np.convolve(c, w, 'valid'), 0, p)
class Cuerpo:
    def __init__(s, A):
        s.A = A; AW = np.array(A.matrix_world); s.n = [b.name.replace('Bip01 ', '') for b in A.data.bones]; s.L = {n: AW @ np.array(A.data.bones['Bip01 ' + n].matrix_local) for n in s.n}; s.p = {n: (A.data.bones['Bip01 ' + n].parent.name.replace('Bip01 ', '') if A.data.bones['Bip01 ' + n].parent else None) for n in s.n}; s.AWi = np.linalg.inv(AW); s.X = {n: s.L[n][:3, 3] for n in s.n}
        s.dep = dict(s.p); s.dep.update({'L Thigh': 'Pelvis', 'R Thigh': 'Pelvis', 'L Clavicle': 'Spine2', 'R Clavicle': 'Spine2'}); s.pal = {}
        for l, sg in (('L', -1), ('R', 1)): h = u(s.X[f'{l} Finger2'] - s.X[f'{l} Hand']); a = s.X[f'{l} Finger4'] - s.X[f'{l} Finger1']; n = u(np.cross(h, a)); n = n if n[0] * sg > 0 else -n; s.pal[l] = (h, n)
    def clip(s, nombre, a, b, yaw=None, k=5):
        """giros globales del clip, ya sin la orientacion inicial; lista de dict hueso->D y cadera (m)"""
        _, G, X = lee_bvh(nombre); T = range(a, b); d = {}; R0 = None
        for h, c in PARES.items(): d[h] = np.einsum('ij,tjk,lk->til', Q, G[c].as_matrix()[a:b], Q)
        f = d['Pelvis'][0] @ [0, -1, 0]; y = np.arctan2(f[0], -f[1]) if yaw is None else yaw; Y = Ro.from_euler('z', -y).as_matrix()
        for h in d: m = Ro.from_matrix(d[h]).as_quat(); m *= np.sign((m * m[:1]).sum(1, keepdims=True)) + (np.abs((m * m[:1]).sum(1, keepdims=True)) < 1e-9); m = suave(m, k); d[h] = Y @ Ro.from_quat(m).as_matrix()
        for l, sg in (('L', 1), ('R', -1)):
            for h, q in (('UpperArm', 'Forearm'), ('Forearm', 'Hand')): d[f'{l} {h}'] = d[f'{l} {h}'] @ gira(s.X[f'{l} {q}'] - s.X[f'{l} {h}'], [sg, 0, 0])
            d[f'{l} Hand'] = d[f'{l} Hand'] @ gira(s.pal[l][0], [sg, 0, 0])
        H = X['Hips'][1:][a:b]; pierna = np.linalg.norm(X['LeftUpLeg'][0] - X['LeftLeg'][0]) + np.linalg.norm(X['LeftLeg'][0] - X['LeftFoot'][0]); H = suave((H - H[0]) @ Q.T @ Y.T * (.83 / pierna), k); return d, H
    def fk(s, D, cad):
        """D: hueso->3x3 global. regresa posiciones"""
        P = {}
        for n in s.n:
            q = s.dep[n]
            if n not in D: D[n] = D[q] if q else np.eye(3)
            P[n] = s.X[n] + cad if q is None else P[q] + D[q] @ (s.X[n] - s.X[q])
        return P
    def ik(s, D, P, a, b, c, meta, polo):
        """dos huesos: a-b-c llega a meta con el codo/rodilla hacia polo"""
        A0, B0, C0 = s.X[a], s.X[b], s.X[c]; l1, l2 = np.linalg.norm(B0 - A0), np.linalg.norm(C0 - B0); v = meta - P[a]; d = np.clip(np.linalg.norm(v), .05, (l1 + l2) * .995); e = u(v); q = np.asarray(polo, float); q = u(q - e * (q @ e)); x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = np.sqrt(max(l1 * l1 - x * x, 1e-8)); Bn = P[a] + e * x + q * h; Cn = P[a] + e * d
        r = np.cross(B0 - A0, C0 - B0); n = np.cross(Bn - P[a], Cn - Bn); D[a] = marco(Bn - P[a], n) @ marco(B0 - A0, r).T; D[b] = marco(Cn - Bn, n) @ marco(C0 - B0, r).T; P[b] = Bn; P[c] = Cn
    def mano(s, l, dedos, palma): h, n = s.pal[l]; return marco(dedos, palma) @ marco(h, n).T
    def dedos(s, D, l, c, pulgar=.3, abre=.0):
        """c: cierre 0..1.5 rad por falange (escalar o 4)"""
        h, n = s.pal[l]; e = np.cross(h, n); c = np.broadcast_to(c, 4)
        for i in range(1, 5):
            for j, f in enumerate(('', '1', '2')): D[f'{l} Finger{i}{f}'] = D[f'{l} Hand'] @ Ro.from_rotvec(e * c[i - 1] * (j + 1)).as_matrix()
        for j, f in enumerate(('', '1', '2')): D[f'{l} Finger0{f}'] = D[f'{l} Hand'] @ Ro.from_rotvec(h * (1 if l == 'R' else -1) * 0 + e * pulgar * (j * .6 + .4)).as_matrix()
    def base(s, D, P):
        """matrices locales de Blender"""
        W = {}; o = {}
        for n in s.n: M = np.eye(4); M[:3, :3] = D[n] @ s.L[n][:3, :3]; M[:3, 3] = P[n]; W[n] = M
        for n in s.n:
            q = s.p[n]; rel = np.linalg.inv(s.L[q]) @ s.L[n] if q else s.AWi @ s.L[n]; o[n] = np.linalg.inv(rel) @ (np.linalg.inv(W[q]) if q else s.AWi) @ W[n]
        return o
    def claves(s, cuadros, f0=1):
        for pb in s.A.pose.bones: pb.rotation_mode = 'QUATERNION'
        ant = {}
        for i, (D, P) in enumerate(cuadros):
            for n, M in s.base(D, P).items():
                l, q, _ = Matrix(M).decompose(); pb = s.A.pose.bones['Bip01 ' + n]
                if n in ant and ant[n].dot(q) < 0: q.negate()
                ant[n] = q; pb.location = l; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f0 + i); pb.keyframe_insert('location', frame=f0 + i)
