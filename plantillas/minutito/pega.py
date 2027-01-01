"""Pega una franja repetida (CORTE) sobre el pase de persona completo, con orilla difuminada. python pega.py <completo> <franja> <salida> x0,x1,y0,y1 f0 f1"""
import sys, cv2, numpy as np
C, Fr, O, k = sys.argv[1:5]; x0, x1, y0, y1 = map(float, k.split(','))
for i in range(int(sys.argv[5]), int(sys.argv[6]) + 1):
    B = cv2.imread(f'{C}_{i:04d}.png', -1).astype(np.float32); q = cv2.imread(f'{Fr}_{i:04d}.png', -1).astype(np.float32); H, W = B.shape[:2]; q = q if q.shape[0] < H else q[H - round(y1 * H):H - round(y0 * H), round(x0 * W):round(x1 * W)]; h, w = q.shape[:2]; X = round(x0 * W); Y = H - round(y0 * H) - h; f = 24
    lx = np.ones(w); lx = np.minimum(lx, np.arange(w) / f) if X > 0 else lx; lx = np.minimum(lx, np.arange(w)[::-1] / f) if X + w < W - 1 else lx; ly = np.minimum(np.minimum(np.arange(h), np.arange(h)[::-1]) / f, 1); m = (np.minimum(lx, 1)[None] * ly[:, None])[..., None]
    pre = lambda x: np.dstack([x[..., :3] * x[..., 3:] / 255, x[..., 3:]]); D = pre(B); D[Y:Y + h, X:X + w] = D[Y:Y + h, X:X + w] * (1 - m) + pre(q) * m; a = D[..., 3:] / 255; cv2.imwrite(f'{O}_{i:04d}.png', np.clip(np.dstack([D[..., :3] / np.maximum(a, 1e-3), D[..., 3:]]), 0, 255).astype(np.uint8))
