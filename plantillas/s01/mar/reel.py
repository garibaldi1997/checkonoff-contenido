"""python reel.py <trabajo> <placas> [t1 t2 ...]: con tiempos saca hoja.jpg; sin ellos, reel.mp4 (video y mezcla.wav)
FOTO REAL: si hay una foto con licencia de una mano metiendo la carta en la bota, va en M() mientras t < c1."""
import json, os, pathlib, subprocess, sys, multiprocessing as mp, numpy as np, cv2
cv2.setNumThreads(1); AQ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
from crayon import *; import reyes
from PIL import Image, ImageDraw
T, PL = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); J = json.load(open(T / 'tiempos.json')); E, FR = J['ev'], J['fr']; FPS = 30; fr = FR
sv = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))); pal = lambda n, i: FR[n]['w'][i][1]
_c = {}
def pl(n):
    if n not in _c: a = np.load(PL / f'{n}.npy').astype(np.float32); _c[n] = a if a.shape[0] == H else cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST if n.split('_')[2][0] == 'P' else cv2.INTER_LINEAR)
    return _c[n]
VIEJO = os.environ.get('VIEJO')  # reel anterior del que se toman tal cual las tomas del ticket (C_)
DN = np.array((.74, .60, -.32))
def mapa(n):
    k = n + '#m'
    if k not in _c: P = pl(n) - 100; s = -P[..., 1] / DN[1]; q = reyes.px(P[..., 0] + DN[0] * s, P[..., 2] + DN[2] * s).astype(np.float32); _c[k] = (cv2.GaussianBlur(q[..., 0], (0, 0), .7), cv2.GaussianBlur(q[..., 1], (0, 0), .7))
    return _c[k]
def mapa_libre(n):
    """igual que mapa(), pero donde estaba el papel pone la pared de atras (para cuando el papel no esta)"""
    k = n + '#l'
    if k not in _c:
        mx, my = mapa(n); g = pl(n[:4] + 'G'); pp = (g[..., 1] > .5) & (g[..., 2] < .5) & (g[..., 0] < .5); pp = cv2.dilate(pp.astype(np.uint8), np.ones((13, 13))) > 0; P = pl(n) - 100; w = (np.abs(P[..., 1]) < .01) & (P[..., 2] > 8) & ~pp; yy, xx = np.nonzero(w); i = np.random.default_rng(0).choice(len(yy), 4000); h, _ = cv2.findHomography(np.float32(np.c_[xx[i], yy[i]]), np.float32(np.c_[mx[yy[i], xx[i]], my[yy[i], xx[i]]]), cv2.RANSAC, 1.5); yy, xx = np.nonzero(pp); q = h @ np.stack([xx, yy, np.ones(len(xx))]); mx, my = mx.copy(), my.copy(); mx[pp] = q[0] / q[2]; my[pp] = q[1] / q[2]; _c[k] = (mx, my)
    return _c[k]
def ventana(x0, x1, z1, z0, nx, nz, t, inc=-.16, hoja=1., bl=5., som=None, borde=.30):
    """mancha de luz de la ventana en la pared: vidrios, marco, una rama que se mece y lo que pase enfrente"""
    m = np.zeros((reyes.GH, reyes.GW), np.float32); w, h = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz): a, b = x0 + i * w + borde / 2, x0 + (i + 1) * w - borde / 2; c, d = z1 - j * h - borde / 2, z1 - (j + 1) * h + borde / 2; reyes.pol(m, np.array([a, b, b, a]), np.array([c + a * inc, c + b * inc, d + b * inc, d + a * inc]))
    if hoja:  # rama
        r = np.random.default_rng(12); k = np.zeros_like(m); e = (x1 - x0) / 8.
        for q in range(3):
            o = np.array([x1 + .6 * e, z1 - (.2 + 1.5 * q) * e + x1 * inc]); an = np.radians(196 + 9 * q + 2.6 * np.sin(t * 1.25 + q) + 1.2 * np.sin(t * 2.9 + 2 * q))
            for u in np.linspace(.08, 1, 13 - 2 * q):
                p = o + e * (4.6 - q) * u * np.array([np.cos(an - .35 * u), np.sin(an - .35 * u)]); la = an + r.choice([-1, 1]) * r.uniform(.5, 1.0) + .10 * np.sin(t * 3.1 + 7 * u); L = e * r.uniform(.38, .58); c = p + L * .5 * np.array([np.cos(la), np.sin(la)]); cv2.ellipse(k, tuple(np.round(reyes.px(*c)).astype(int).tolist()), (int(L * 20 * 1.15), int(L * 20 * .42)), -np.degrees(la), 0, 360, 1., -1, cv2.LINE_AA)
        m *= 1 - .80 * hoja * cv2.GaussianBlur(k, (0, 0), 3)
    if som is not None: m *= 1 - .93 * cv2.GaussianBlur(som, (0, 0), 1.6)
    return cv2.GaussianBlur(m, (0, 0), bl)
def luz(toma, est, sc, ac, gob=None, suf='', tel=0., nP=None):
    A = pl(f'{toma}_{est}_A{suf}') * np.array(ac, np.float32)
    if gob is not None: g = cv2.remap(gob, *(mapa_libre if '_papel' in suf else mapa)(nP or f'{toma}_a_P'), cv2.INTER_LINEAR); A = A + pl(f'{toma}_{est}_S{suf}') * np.array(sc, np.float32) * g[..., None]
    if tel: A = A + np.minimum(pl(f'{toma}_a_T'), 1.5) * np.array((.75, 1., 1.15), np.float32) * tel * (1 - pant(toma))[..., None]
    return A
def pant(toma): g = pl(f'{toma}_a_G'); return ((g[..., 0] > .5) & (g[..., 1] > .5) & (g[..., 2] < .5)).astype(np.float32)
def tono(x, e=1.): x = np.maximum(x * e, 0); y = x * (1 + x / 7.5) / (1 + x * .92); return np.clip(y, 0, 1) ** (1 / 2.2) * 255
def mete(toma, est, sc, ac, gob, d, nP=None):
    """papel que entra o sale de la bota: d pixeles desde su lugar (negativo = arriba)"""
    nP = nP or f'{toma}_a_P'
    if abs(d) < .4 and toma + '#b' in _c: return luz(toma, est, sc, ac, gob, nP=nP)
    B = luz(toma, est, sc, ac, gob, '_papel', nP=nP); X = pl(f'{toma}_{est}_A_botax') * (np.array(ac, np.float32) + np.array(sc, np.float32) * (1.35 if est == 'a' else .85))
    M = np.float32([[1, 0, 0], [0, 1, d]]); gb = pl(f'{toma}_{est}_G_botax'); ge = gb[..., 1] * (gb[..., 2] < .5) * (gb[..., 0] < .5); g = pl(f'{toma}_{est}_G'); k = toma + '#b'
    if k not in _c:  # orilla de enfrente de la bota: el papel solo se ve arriba de ella
        de = (g[..., 2] > .5) & (g[..., 1] < .5) & (ge > .5); co = np.nonzero(de.sum(0) > 20)[0]; lab = np.array([np.nonzero(de[:, c])[0].min() for c in co], float); lab = cv2.GaussianBlur(np.interp(np.arange(W), co[4:-4], lab[4:-4]).astype(np.float32)[None], (0, 0), 4)[0]; i = co[0] + 14; lab[:i] = lab[i] - .55 * (i - np.arange(i)).clip(0, 60) - 4; _c[k] = np.clip(lab[None] - np.arange(H)[:, None] + .5, 0, 1).astype(np.float32), lab
    arr, lab = _c[k]
    if d < 0:  # lo que estaba hundido es papel liso
        y, x = np.mgrid[0:H, 0:W]; f = y > lab[None] - 10; q = (ge > .5) & ~f & (y > lab[None] - 46) & (y < lab[None] - 26); c = np.median(X[q], 0); u = np.clip((y - lab[None] + 46) / 30, 0, 1)[..., None] * (ge > .5)[..., None]; X = X * (1 - u) + c * u
    a = np.clip(cv2.warpAffine(ge.astype(np.float32), M, (W, H)) * arr, 0, 1)[..., None]
    return B * (1 - a) + cv2.warpAffine(X, M, (W, H)) * a
def acerca(I, z, cx=540, cy=960): return I if abs(z - 1) < 1e-4 else cv2.warpAffine(I, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# ---------- letra
def renglones(tx, f, an):
    ws = tx.split(); n = len(ws); tot = f.getlength(tx); k = int(np.ceil(tot / an)); best = None
    import itertools
    while best is None:
        for c in itertools.combinations(range(1, n), k - 1):
            L = [' '.join(ws[a:b]) for a, b in zip((0,) + c, c + (n,))]; g = [f.getlength(l) for l in L]
            if max(g) <= an and (best is None or max(g) - min(g) < best[0]): best = (max(g) - min(g), L)
        k += 1
    return best[1]
def subt(I, t, n, y=330, col=(255, 255, 255), som=None, tam=74, hasta=None, x=86, an=850):
    f0, f1 = FR[n]['t'], (hasta or FR[n]['f'] + .45)
    if t < f0 - .06 or t > f1: return I
    f = fu(tam); L = renglones(FR[n]['tx'], f, an); A = Image.new('L', (W, H), 0); d = ImageDraw.Draw(A); i = 0
    for r, l in enumerate(L):
        xx = x
        for w in l.split():
            a = np.clip((t - FR[n]['w'][i][1] + .07) / .10, 0, 1)
            if a > 0: d.text((xx, y + r * tam * 1.16 + (1 - a) * 8), w, font=f, fill=int(255 * a), anchor='ls')
            xx += f.getlength(w + ' '); i += 1
    m = np.array(A).astype(np.float32) / 255 * float(np.clip((f1 - t) / .12, 0, 1)); y1 = int(y + len(L) * tam * 1.2 + 60); y0 = max(int(y - tam - 60), 0); q = m[y0:y1]
    if som is not None: b = np.clip(cv2.GaussianBlur(q, (0, 0), 13) * 1.9, 0, 1)[..., None] * .55; I[y0:y1] = I[y0:y1] * (1 - b) + np.array(som, np.float32) * b
    I[y0:y1] = I[y0:y1] * (1 - q[..., None]) + np.array(col, np.float32) * q[..., None]; return I
# ---------- luces de la noche (lineales)
mz = lambda a, b, u: tuple(np.array(a) * (1 - u) + np.array(b) * u)
TARDE = ((1.75, 1.02, .70), (.98, .74, .74)); AZUL = ((.0, .0, .0), (.29, .57, .80)); NOCHE = ((1.12, 1.62, 1.60), (.125, .40, .50)); ALBA = ((1.62, 1.28, .74), (1.16, 1.0, .98))
def M(t):
    if t < E['c1']:
        p = np.clip((t - .06) / .46, 0, 1); d = -62 * (1 - p ** 1.9); d += 4 * np.sin(np.clip((t - .52) / .2, 0, 1) * np.pi)
        g = ventana(-3.3 + .10 * t, 2.9 + .10 * t, 13.1 + .05 * t, 6.4, 2, 2, t, bl=5); I = tono(mete('M', 'a', *TARDE, g, d)); I = acerca(I, 1 + .012 * t, 480, 960); return subt(I, t, '01', col=(92, 32, 44), hasta=E['c1'] + 1)
    if t < E['f']:
        u = (t - E['m2']) / (E['f'] - E['m2']); k = sv(u, .0, .80); s, a = mz(TARDE[0], (.9, .30, .30), sv(u, 0, .45)), mz(mz(TARDE[1], (.62, .46, .72), sv(u, 0, .45)), AZUL[1], sv(u, .35, .95)); s = tuple(np.array(s) * (1 - sv(u, .30, .72)))
        g = ventana(-3.1 + 2.6 * k, 3.1 + 2.6 * k, 13.2 + 1.7 * k, 6.4 + 1.7 * k, 2, 2, t * 2.2, bl=5); on = float(np.clip((t - E['zum'][0]) / .06, 0, 1)); I = tono(luz('M', 'a', s, a, g, tel=.42 * on)); 
        if on: I = pantalla(I, 'M', t, on)
        I = acerca(I, 1.03 + .02 * u, 480, 960); c = (255, 252, 244); return subt(I, t, '03', col=c, som=mz((120, 44, 66), (20, 60, 80), sv(u, .28, .5)), hasta=E['f'] + 1)
    if t < E['carta']:  # el camello
        k = t - E['cam']; sm_ = reyes.sombra_camello(t, E, -1.80, 8.30, .80); g = ventana(-5.0, 3.6, 17.6, 5.4, 2, 2, t, hoja=.0, bl=2.6, som=sm_); I = luz('K', 'a', *NOCHE, g); u = sv(t, E['bebe'] + .30, E['bebe'] + 1.25)
        if u > 0: I[1160:1580, 360:626] = I[1160:1580, 360:626] * (1 - u) + luz('K', 'd', *NOCHE, g)[1160:1580, 360:626] * u  # se toma el agua
        I = tono(I); return acerca(I, 1.0 + .012 * k, 460, 1150)
    k = t - E['alba']; u = sv(k, -.2, .9); g = ventana(-3.2, 2.9, 13.4, 6.6, 2, 2, t, bl=6); s, a = tuple(np.array(ALBA[0]) * (.35 + .65 * u)), mz((.55, .66, .86), ALBA[1], u); I = luz('M', 'd', s, a, g, '_papel')  # agua a medias y pasto mordido; el ticket todavia no sale
    return acerca(tono(I), 1.0 + .03 * k, 460, 900)
def W_(t):
    k = t - E['w']; g = ventana(-5.7, 7.6, 19.9, 4.9, 3, 3, t, inc=-.05, hoja=0, bl=3.2, som=reyes.sombra(t, E), borde=.34); I = acerca(tono(luz('W', 'a', *NOCHE, g)), 1.0 + .010 * k, 480, 1200); c = (252, 252, 244); I = subt(I, t, '11', col=c, som=(14, 52, 64), hasta=FR['12']['t'] - .07); return subt(I, t, '12', col=c, som=(14, 52, 64), hasta=E['cam'] + 1)
# ---------- celular
def interfaz(n, sc=0.):
    k = f'ui{n}'
    if k not in _c:
        w, h = 700, 1500; I = Image.new('RGB', (w, h), (226, 238, 240)); d = ImageDraw.Draw(I); d.rectangle((0, 0, w, 190), fill=(24, 92, 106)); d.ellipse((40, 66, 134, 160), fill=(240, 176, 60)); d.text((168, 112), 'Turno tarde', font=fu(62), fill=(255, 255, 255), anchor='lm')
        y = 236
        def glob(y, tx, mio, hora):
            f = fu(74); L = renglones(tx, f, 500); b = max(f.getlength(l) for l in L) + 64; hh = len(L) * 86 + 84; x = w - 30 - b if mio else 30; d.rounded_rectangle((x, y, x + b, y + hh), 40, fill=(178, 226, 214) if mio else (255, 255, 255)); [d.text((x + 32, y + 28 + i * 86), l, font=f, fill=(28, 44, 62), anchor='lt') for i, l in enumerate(L)]; d.text((x + b - 26, y + hh - 20), hora, font=fu(38, 400), fill=(110, 124, 134), anchor='rs'); return y + hh + 34
        y = glob(y, '¿Me pasas las faltas?', True, '5:58') if n == 1 else y
        for i in range(1 if n == 1 else 3): y = glob(y, 'Ahorita te mando las faltas', False, ('6:12', '6:13', '6:14')[i])
        _c[k] = np.array(I).astype(np.float32)
    return _c[k]
def pantalla(I, toma, t, on):
    q = np.float32(json.load(open(PL / f'{toma}.json'))['pantalla']); u = interfaz(1 if t < E['zum'][1] else 2); M_ = cv2.getPerspectiveTransform(np.float32([[0, 0], [700, 0], [700, 1500], [0, 1500]]), q); X = cv2.warpPerspective(cv2.GaussianBlur(u, (0, 0), 1.) if toma == 'F' else cv2.GaussianBlur(u, (0, 0), 3), M_, (W, H), flags=cv2.INTER_AREA); m = cv2.GaussianBlur(pant(toma), (0, 0), .8)[..., None] * on; return I * (1 - m) + X * m
def F_(t):
    z = E['zum']; off = z[1] - .30; on = 1. if t < off else float(np.clip(1 - (t - off) / .07, 0, 1)) if t < z[1] else float(np.clip((t - z[1]) / .05, 0, 1)); vib = sum(np.sin((t - q) * 170) * 3.2 * (0 < t - q < .40) for q in z); k = t - E['f']
    I = tono(luz('F', 'a', (0, 0, 0), (.20, .52, .72), None, tel=.36 * on)); I = pantalla(I, 'F', t, on)
    if vib: q = json.load(open(PL / 'F.json'))['pantalla']; I = cv2.warpAffine(I, np.float32([[1, 0, vib], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    I = acerca(I, 1.0 + .014 * k, 440, 1000); return subt(I, t, '04', col=(255, 255, 250), som=(14, 46, 62), hasta=E['c2'] + 1)
# ---------- crayones
def C1(t):
    d = Dibujo(t); a = E['c1']; f = FR['02']['f']; n = 24
    for j in range(24): x, y = 126 + j % 6 * 142, 600 + j // 6 * 142; d.trazo(caja(x, y, 112, 110), 9, TINTA, a - .2 + (j % 6 + j // 6) * .022, .12)
    for j in range(24):
        x, y = 126 + j % 6 * 142, 600 + j // 6 * 142; r = np.random.default_rng(j); q = r.uniform(-7, 7, 6); d.trazo([(x + 22 + q[0], y + 56 + q[1]), (x + 48 + q[2], y + 92 + q[3]), (x + 112 + q[4], y - 8 + q[5])], 17, (ROJO, MORADO, (222, 140, 14))[(j + j // 6) % 3], a + .30 + j * (f - a - .35) / 24, .085)
    d.texto(540, 1290, '24 quincenas', 138, ROJO, pal('02', 6) + .05, .75, gordo=3); return subt(d.sobre(papel(DURAZNO), int(t * 7)), t, '02', y=360, col=(92, 32, 44), hasta=E['m2'] + 1)
def C2(t):
    d = Dibujo(t); a = E['c2']; o = MOSTAZA
    for i, (x, y) in enumerate(((330, 800), (250, 745), (390, 700))): b = a - .1 + i * .10; d.disco(x, y, 88, 15, o, b, .28, sem=i, g=.4 + i); d.trazo(circ(x, y, 98), 12, (200, 122, 12), b, .25); d.trazo([(x - 34, y + 12), (x - 8, y - 34), (x + 14, y + 24), (x + 38, y - 24)], 10, (150, 84, 8), b + .2, .12)
    r = E['raya']; [d.trazo(p, 24, ROJO, r[0] + q, .15) for p, q in (([(150, 590), (330, 760), (500, 905)], 0), ([(505, 600), (330, 750), (150, 900)], .19))]
    b = pal('05', 5) - .12; cx, cy = 765, 915; d.raya(cx - 92, cy - 40, cx + 92, cy + 62, 15, (196, 108, 200), b, .4, sem=3); d.trazo([(cx - 112, cy - 46), (cx + 112, cy - 46), (cx + 84, cy + 48), (cx + 34, cy + 80), (cx + 58, cy + 122), (cx - 58, cy + 122), (cx - 34, cy + 80), (cx - 84, cy + 48), (cx - 112, cy - 46)], 13, BLANCO, b, .35)
    for i in range(3): u = np.linspace(0, 1, 26); al = np.clip((t - b - .25) / 1.1, 0, 1); d.trazo([(cx + (i - 1) * 46 + np.sin(7 * v - t * 3.4 + i * 1.3) * (10 + 34 * v), cy - 66 - v * 250 * (1 - .12 * abs(i - 1)) * max(al, .02)) for v in u], 12, (214, 198, 226), b + .2)
    [d.trazo(p, 24, ROJO, r[1] + q, .15) for p, q in (([(610, 640), (770, 860), (930, 1050)], 0), ([(935, 660), (770, 850), (605, 1040)], .19))]
    b = pal('06', 0) - .1; cx, cy = 400, 1215; d.raya(cx - 88, cy - 30, cx + 90, cy + 150, 15, (222, 120, 84), b + .1, .5, sem=5); d.trazo([(cx - 52, cy - 128), (cx + 52, cy - 128), (cx + 50, cy - 80), (cx + 104, cy - 20), (cx + 100, cy + 160), (cx - 100, cy + 160), (cx - 104, cy - 20), (cx - 50, cy - 80), (cx - 52, cy - 128)], 13, BLANCO, b, .4); d.raya(cx - 40, cy - 172, cx + 42, cy - 134, 14, o, b + .3, .15, sem=6)
    tr = 6 * np.sin(t * 9); d.texto(cx, cy + 62, '?', 190, BLANCO, pal('06', 2), .15, gordo=5); q = pal('06', 5)
    for i, (x, y, s_, g) in enumerate(((610, 1230, 210, -12), (745, 1290, 160, 10), (860, 1215, 240, -6))): d.texto(x, y, '?', s_, (o, (232, 120, 104), (196, 150, 220))[i], q + .16 * i, .12, gordo=4, ang=g + tr * (1 if i % 2 else -1))
    I = d.sobre(papel(PETROLEO), int(t * 7)); c = (252, 248, 238); return subt(subt(I, t, '05', y=350, col=c, hasta=FR['06']['t'] - .07), t, '06', y=350, col=c, hasta=E['c3'] + 1)
def C3(t):
    d = Dibujo(t); a = E['c3']; x0, y0, cw, ch = 112, 600, 172, 230
    for j in range(15): x, y = x0 + j % 5 * cw, y0 + j // 5 * (ch + 8); d.trazo(caja(x, y, cw - 14, ch - 14), 9, TINTA, a - .15 + j * .022, .12)
    p = 14; x, y = x0 + 4 * cw, y0 + 2 * (ch + 8); d.raya(x + 14, y + 70, x + cw - 28, y + ch - 28, 16, MOSTAZA, a + .3, .4, sem=9)
    for j in range(15): d.texto(x0 + j % 5 * cw + 40, y0 + j // 5 * (ch + 8) + 44, str(j + 1), 58, TINTA, a - .05 + j * .022, w=400, gordo=1)
    d.texto(x + 78, y + 128, 'pago', 66, TINTA, a + .6, .15, gordo=2)
    q = E['cae']; k = np.clip((t - (q - .75)) / .75, 0, 1); tx, ty = x0 + 3 * cw + 78, y0 + 122
    if t > q - 1.5:  # la falta llega a su dia
        k0 = np.clip((t - (q - 1.5)) / .3, 0, 1); sx, sy = 250, 1030; e = k ** 1.7; X = sx + (tx - sx) * e; Y = sy + (ty - sy) * e - 330 * np.sin(np.pi * e) * .55; s_ = (1.25 - .25 * e) * (.6 + .4 * k0); b = np.exp(-((t - q) * 9) ** 2) * .10 if t > q else 0; w_, h_ = 78 * s_ * (1 + b), 46 * s_ * (1 - b * 2); d.raya(X - w_, Y - h_, X + w_, Y + h_, 18, ROJO, 0, 0, sem=2, paso=15); d.trazo(caja(X - w_, Y - h_, 2 * w_, 2 * h_, 0) if 0 else [(X - w_, Y - h_), (X + w_, Y - h_), (X + w_, Y + h_), (X - w_, Y + h_), (X - w_, Y - h_)], 11, ROJO); d.texto(X, Y + 4, 'falta', int(62 * s_), BLANCO, gordo=2)
    b = pal('08', 0); u = np.linspace(0, 1, 30); P = [((1 - v) ** 2 * 700 + 2 * v * (1 - v) * 560 + v * v * 838, (1 - v) ** 2 * 830 + 2 * v * (1 - v) * 1010 + v * v * 1130) for v in u]
    d.trazo(P, 14, MORADO, b, .30); d.trazo([(790, 1120), (842, 1132), (846, 1080)], 14, MORADO, b + .3, .1); b = pal('08', 3) + .10; d.trazo([(560, 940), (740, 1080)], 24, ROJO, b, .16); d.trazo([(740, 930), (565, 1090)], 24, ROJO, b + .23, .14)
    I = d.sobre(papel(CREMA), int(t * 7)); c = (52, 40, 86); return subt(subt(I, t, '07', y=330, col=c, hasta=FR['08']['t'] - .07), t, '08', y=350, col=c, hasta=E['c4'] + 1)
def C4(t):
    d = Dibujo(t); a = E['c4']; s6 = E['seis']; cx, cy, R = 600, 860, 250; ag = t - s6; sh = 7 * np.sin(ag * 60) * np.exp(-ag * 6) if ag > 0 else 0; cx += sh
    d.disco(cx, cy, R - 12, 22, (250, 240, 220), a - .25, .2, paso=24, sem=4); d.trazo(circ(cx, cy, R, n=90), 20, MOSTAZA, a - .2, .3)
    for h in range(12): g = h * np.pi / 6; d.trazo([(cx + np.sin(g) * (R - 46), cy - np.cos(g) * (R - 46)), (cx + np.sin(g) * (R - 24), cy - np.cos(g) * (R - 24))], 13, TINTA, a + .02 * h)
    n = np.clip(np.floor((t - a - .25) / ((s6 - a - .25) / 10)) + 1, 0, 10); f = (t - a - .25) / ((s6 - a - .25) / 10); f = n if n in (0, 10) else n - 1 + min((f % 1) * 4, 1); hr = 3.5 + f * .25; g = hr * np.pi / 6; m = (hr % 1) * 2 * np.pi; d.trazo([(cx, cy), (cx + np.sin(m) * 190, cy - np.cos(m) * 190)], 15, TINTA, a); d.trazo([(cx, cy), (cx + np.sin(g) * 128, cy - np.cos(g) * 128)], 24, ROJO, a); d.disco(cx, cy, 17, 14, TINTA, a)
    b = pal('09', 5); d.raya(112, 590, 300, 780, 22, BLANCO, b - .1, .22, sem=7, paso=22); d.trazo(caja(106, 580, 200, 206), 11, MOSTAZA, b - .1, .22); d.raya(112, 584, 300, 622, 16, ROJO, b, .15, sem=8); d.texto(206, 712, '15', 130, TINTA, b + .05, .15, gordo=3)
    b = FR['10']['t'] - .12
    if t > b:
        k = min((t - b) / .16, 1); k = k * (1 + .22 * np.sin(k * np.pi)); v = 5 * np.sin((t - b) * 48) * np.exp(-(t - b) * 5); X, Y = 540 + v, 1262; w_, h_ = 400 * k, 104 * k; d.raya(X - w_, Y - h_, X + w_, Y + h_, 30, BLANCO, 0, 0, sem=3, paso=26, inc=.1); d.trazo([(X + 190 * k, Y + h_), (X + 262 * k, Y + h_ + 58 * k), (X + 270 * k, Y + h_ - 4)], 26, BLANCO); d.texto(X, Y + 2, 'se me pasó uno', int(112 * min(k, 1)) + 4, ROJO, b + .06, gordo=3)
    I = d.sobre(papel(LILA), int(t * 7)); c = (252, 248, 238); return subt(subt(I, t, '09', y=330, col=c, hasta=FR['10']['t'] - .07), t, '10', y=350, col=c, hasta=E['w'] + 1)
# ---------- la carta, de cerca
def CARTA(t):
    if 'carta' not in _c:
        I = Image.fromarray(papel((250, 246, 236)).astype('uint8')); d = ImageDraw.Draw(I); ti = (28, 52, 92)
        for i in range(15): d.line([(0, 192 + i * 120), (W, 192 + i * 120)], fill=(196, 214, 224), width=3)
        for i, l in enumerate(('No el día que pago.', 'Ustedes me entienden.', '   Atte.: la de nómina')): d.text((158, 432 + i * 120 - 8), l, font=fu(74, 400), fill=ti, anchor='ls')
        m = np.array(I).astype(np.float32); _c['carta'] = m
        s = reyes.sombra(30., dict(para=0., inclina=0)); _c['som'] = s
    B = _c['carta'].copy(); L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L); x0 = 158
    for (tx, y, n, i0, i1) in (('P. D.', 912, '13', 0, 3), ('¿Ustedes a', 1032, '14', 0, 2), ('qué hora checan?', 1152, '14', 2, 5)):
        a, b = FR[n]['w'][i0][1] - .05, FR[n]['w'][i1 - 1][2]; k = np.clip((t - a) / (b - a), 0, 1)
        if k > 0: f = fu(92); T_ = Image.new('L', (W, H), 0); ImageDraw.Draw(T_).text((x0, y - 12), tx, font=f, fill=255, anchor='ls'); T_.paste(0, (int(x0 + f.getlength(tx) * k), 0, W, H)); L.paste(255, (0, 0), T_)
    m = np.array(L).astype(np.float32)[..., None] / 255; B = B * (1 - m) + np.array((196, 40, 30), np.float32) * m
    k = t - E['carta']; q = _c['som']; b = .012 * np.sin(t * 1.7); s = cv2.warpAffine(q, np.float32([[1.72, 0, -285 + 10 * np.sin(t * .9)], [0, 1.72, 815 + 900 * b]]), (W, H)); lu = np.zeros((H, W), np.float32)
    for x in (-60, 470, 1000): cv2.fillPoly(lu, [np.int32([[x, -60], [x + 495, -60], [x + 640, H + 60], [x + 145, H + 60]])], 1.)
    lu = cv2.GaussianBlur(lu, (0, 0), 12) * (1 - .86 * cv2.GaussianBlur(s, (0, 0), 5)); X = (B / 255) ** 2.2; X = X * (np.array((.15, .33, .42), np.float32) + np.array((.52, .64, .62), np.float32) * lu[..., None]); I = np.clip(X, 0, 1) ** (1 / 2.2) * 255; G = cv2.getRotationMatrix2D((540, 960), 2.2, 1.09 + .012 * k); return cv2.warpAffine(I, G, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def C_(t):
    k = np.clip((t - E['imp']) / 1.15, 0, 1); n = 9; k = (np.floor(k * n) + sv(k * n % 1, 0, .7)) / n if k < 1 else 1.; g = ventana(-3.4, 2.6, 13.6, 6.6, 2, 2, t, bl=9); d = 800 * (1 - k); I = tono(mete('C', 'd', *ALBA, g, d, nP='C_d_P'))
    if 'logo' not in _c:  # logo oficial, 300 px de ancho, solo girado lo mismo que el ticket
        q = np.array(json.load(open(PL / 'C.json'))['logo']); L = Image.open(AQ.parents[2] / 'marca/logo-checkonoff.png').convert('RGBA'); L = L.convert('RGBa').resize((300, round(300 * L.height / L.width)), Image.LANCZOS); L = np.array(L).astype(np.float32); an = np.arctan2(*(q[2] - q[0])[::-1]); R = np.array([[np.cos(an), -np.sin(an)], [np.sin(an), np.cos(an)]]); _c['logo'] = L, np.float32(np.c_[R, q[1] - R @ np.array([L.shape[1] / 2, L.shape[0] / 2])])
    L, m = _c['logo']; m = m.copy(); m[1, 2] += d; X = cv2.warpAffine(L, m, (W, H), flags=cv2.INTER_CUBIC).clip(0, 255); v = _c['C#b'][0][..., None]; return I * (1 - X[..., 3:] / 255 * v) + X[..., :3] * v
def cuadro(t):
    for f, n in ((M, 'c1'), (C1, 'm2'), (M, 'f'), (F_, 'c2'), (C2, 'c3'), (C3, 'c4'), (C4, 'w'), (W_, 'cam'), (M, 'carta'), (CARTA, 'alba'), (M, 'c'), (C_, 'fin')):
        if t < E[n]: break
    
    if VIEJO and f is C_: return None
    I = f(t); r = np.random.default_rng(int(round(t * FPS)) % 7); return np.clip(I + r.normal(0, 1.1, (H, W, 1)).astype(np.float32), 0, 255).astype(np.uint8)
if __name__ == '__main__':
    ts = [float(x) for x in sys.argv[3:]]
    if ts:
        O = [cv2.resize(cuadro(t)[..., ::-1], (360, 640), interpolation=cv2.INTER_AREA) if len(ts) > 1 else cuadro(t)[..., ::-1] for t in ts]; c = 6
        if len(O) > 1: O += [O[0] * 0] * (-len(O) % c if len(O) > c else 0); O = np.vstack([np.hstack(O[i:i + c]) for i in range(0, len(O), c)]) if len(O) > c else np.hstack(O)
        else: O = O[0]
        cv2.imwrite(str(T / 'hoja.jpg'), O, [1, 90]); sys.exit()
    n = int(E['fin'] * FPS); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', str(T / 'mezcla.wav'), '-c:v', 'libx264', '-threads', '2', '-preset', 'medium', '-crf', '17', '-maxrate', '9500k', '-bufsize', '16M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(T / 'reel.mp4')], stdin=subprocess.PIPE)
    v = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VIEJO, '-vf', 'scale=in_color_matrix=bt709', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE) if VIEJO else None
    with mp.Pool(2) as P:
        for i, I in enumerate(P.imap(cuadro, [i / FPS for i in range(n)], chunksize=6)):
            o = v.stdout.read(W * H * 3) if v else None; p.stdin.write(o if I is None else I.tobytes())
            if i % 150 == 0: print(i, n, flush=True)
    p.stdin.close(); p.wait()
