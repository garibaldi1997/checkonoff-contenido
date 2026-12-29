"""Prepara al perro: foto real con licencia de Unsplash (Celine Lityo, unsplash.com/photos/wTibDJcDkyY), recortada con ISNet.
python perro.py <foto 2400 px> <isnet.onnx> <tx>  ->  perro.png (entero), cabeza.png (solo cabeza). El pelo se pasa de crema a cafe y a la plaquita se le borra el nombre."""
import sys, numpy as np, cv2
I = cv2.imread(sys.argv[1]).astype(np.float32); H, W = I.shape[:2]; tx = sys.argv[3]
import onnxruntime as ort
o = ort.SessionOptions(); o.intra_op_num_threads = 2; s = ort.InferenceSession(sys.argv[2], o); C = I[300:, 500:]; q = cv2.resize(C, (1024, 1024), interpolation=cv2.INTER_AREA)[:, :, ::-1] / 255 - .5; m = s.run(None, {s.get_inputs()[0].name: q.transpose(2, 0, 1)[None]})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min())
A = np.zeros((H, W), np.float32); A[300:, 500:] = cv2.resize(m, (C.shape[1], C.shape[0]), interpolation=cv2.INTER_CUBIC); A = np.clip(A, 0, 1)
L = I.mean(2); z = np.zeros_like(A); z[740:850, 1340:1545] = 1; z[850:1190, 1180:1290] = 1; z[740:800, 1950:2010] = 1; A *= 1 - z * np.clip((112 - cv2.GaussianBlur(L, (0, 0), 2)) / 25, 0, 1)
cv2.fillPoly(A, [np.array([(1300, 700), (1550, 700), (1540, 770), (1440, 850), (1350, 860)])], 0.)
# orilla de rizos: el borde se decide con el detalle de la foto, no con una curva lisa
A = np.clip((cv2.GaussianBlur(A, (0, 0), 1.2) - .42) / .46, 0, 1); borde = (A > .02) & (A < .98); fg = I.copy(); k = (A > .97).astype(np.float32); num = cv2.GaussianBlur(I * k[..., None], (0, 0), 9); den = cv2.GaussianBlur(k, (0, 0), 9)[..., None]; ext = num / np.maximum(den, 1e-3); fg = np.where((A < .97)[..., None] & (den > .02), ext * .75 + I * .25, I)
# plaquita sin nombre
x0, y0, x1, y1 = 900 + int(497 * 1.3), 450 + int(782 * 1.3), 900 + int(630 * 1.3), 450 + int(880 * 1.3); R = fg[y0:y1, x0:x1]; g = R.mean(2); sat = R.max(2) - R.min(2); pl = cv2.morphologyEx(((sat < 45) & (g > 70)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); pl = cv2.erode(pl, np.ones((7, 7), np.uint8)); liso = cv2.GaussianBlur(cv2.medianBlur(np.clip(R, 0, 255).astype(np.uint8), 31).astype(np.float32), (0, 0), 6); w = cv2.GaussianBlur(pl.astype(np.float32), (0, 0), 2)[..., None]; fg[y0:y1, x0:x1] = R * (1 - w) + (liso * .93 + np.random.default_rng(1).normal(0, 2.5, g.shape)[..., None]) * w
# cafe
b, gg, r = [fg[..., i] / 255 for i in range(3)]; rojo = np.clip(((r - np.maximum(b, gg)) / np.maximum(r, .02) - .37) / .13, 0, 1); rojo = cv2.GaussianBlur(rojo, (0, 0), 1.5); gris = np.zeros_like(r); gris[y0 - 130:y1 + 12, x0 - 12:x1 + 14] = 1; gris = cv2.GaussianBlur(gris, (0, 0), 5) * np.clip(1 - (r - b) * 5, 0, 1)
l = (.3 * r + .5 * gg + .2 * b); l = l * .90 + 0.6 * (l - cv2.GaussianBlur(l, (0, 0), 5)) + .55 * (l - cv2.GaussianBlur(l, (0, 0), 30));  # el hocico y el copete vienen casi quemados: se les saca el rizo
u = np.clip(l * 1.04, 0, 1) ** 1.75; caf = np.stack([u * .37 + .016, u * .53 + .018, u * .80 + .026], -1); caf = caf * .82 + np.stack([b * .50, gg * .56, r * .66], -1) ** 1.6 * .30
k = np.clip(rojo + gris, 0, 1)[..., None]; base = np.stack([b, gg, r], -1); O = caf * (1 - k) + base * np.array([.92, .92, .95]) * k
A = np.clip(cv2.GaussianBlur(A, (0, 0), 3.6) * 1.22 - .20, 0, 1)  # orilla suave y medio pixel adentro
X0, Y0, X1, Y1 = 780, 540, 2240, 3080; O = np.clip(O * 255, 0, 255); out = np.dstack([O, A * 255])[Y0:Y1, X0:X1].astype(np.uint8); cv2.imwrite(tx + '/perro.png', out)
P = np.array([(200, 600), (255, 590), (330, 640), (440, 668), (510, 680), (560, 662), (590, 634), (620, 645), (700, 678), (745, 687), (790, 668), (822, 654), (880, 650), (960, 600), (1040, 520), (1040, 60), (200, 60)]) * 1.3 + [900 - X0, 450 - Y0]
M = np.zeros(out.shape[:2], np.float32); cv2.fillPoly(M, [P.astype(np.int32)], 1.); M = cv2.GaussianBlur(M, (0, 0), 3); cab = out.copy()
# la cabeza suelta termina en la boca: la mandibula de abajo, sin cuello atras, se leia como una tira de recorte
cx = np.arange(out.shape[1]); cy = np.interp(cx, np.array([0, 20, 60, 110, 160, 200, 250, 300, 340, 362, 400, 440, 470]) + 780, np.array([400, 330, 262, 230, 244, 256, 264, 266, 260, 250, 232, 236, 400]) + 500.); cy += cv2.GaussianBlur(np.random.default_rng(3).normal(0, 9, (1, len(cx))), (0, 0), 3)[0]; yy = np.arange(out.shape[0])[:, None]; M *= np.clip((cy[None] - yy) / 14 + .5, 0, 1); hoc = np.clip((cx - 880) / 40, 0, 1) * np.clip((1200 - cx) / 40, 0, 1); cab[..., :3] = (cab[..., :3] * (1 - .55 * hoc[None] * np.exp(-np.maximum(cy[None] - yy, 0) / 26.))[..., None]).astype(np.uint8)
rojo[:Y0 + 690] = 0; cab[..., 3] = (out[..., 3] * M * (1 - np.clip(cv2.GaussianBlur(cv2.dilate(rojo, np.ones((7, 7))), (0, 0), 1.5) * 1.3, 0, 1))[Y0:Y1, X0:X1]).astype(np.uint8); cv2.imwrite(tx + '/cabeza.png', cab)
for n, q in (('perro', out), ('cabeza', cab)): a = q[..., 3:].astype(float) / 255; cv2.imwrite(f'{tx}/{n}_v.jpg', cv2.resize(q[..., :3] * a + np.array([150, 190, 160]) * (1 - a), None, fx=.45, fy=.45, interpolation=cv2.INTER_AREA))
print(out.shape)
