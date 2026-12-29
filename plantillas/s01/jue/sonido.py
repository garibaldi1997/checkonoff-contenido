"""Platica en la oficina sobre lo que paso en la calle.  python sonido.py <trabajo>  ->  mezcla.wav y tiempos.json
La pista del reel: los cuatro botonazos suenan, el timbre no. Despues del cuarto se deja un hueco para esperarlo.
Ladrido de poodle (fabiopx), risa (sagetyrtle) y pajaros (keweldog): Freesound, los tres CC0, tomados de ESC-50."""
import json, subprocess, sys, wave, pathlib, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
A = pathlib.Path(__file__).resolve().parent; R = A.parents[2]; SR = 48000; rng = np.random.default_rng(7); out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True, parents=True)
# (id, archivo, palabras [a:b] o None, espera desde que acabo lo anterior, ganancia, velocidad, pausa interna maxima)
G = [('c1', '01b', None, .22, 1, 1.05, .15), ('t1', '02b', None, -.06, 1.04, 1.05, .16), ('c2', '03b', None, .10, .96, 1.02, .10), ('t2', '04b', (0, 5), .16, 1.05, 1.02, .12), ('t3', '04b', (5, 10), 1.80, 1, 1.04, .12),
     ('c3', '05b', None, .24, 1, 1.05, .14), ('t4', '06a', None, .20, .98, 1.0, .34), ('c4', '07b', None, .78, .94, 1.0, .14), ('t5', '08b', None, .16, .98, 1.02, .20), ('c5', '09b', None, .34, .95, 1.04, .16),
     ('c6', '10b', None, .62, 1, 1.0, .34), ('c7', '11b', None, .42, 1.02, 1.0, .10), ('c8', '12b', None, .92, 1, 1.05, .30), ('t6', '13a', None, .14, .98, 1.0, .1), ('c9', '14a', None, 1.10, 1, .97, .1)]
def f(x, a, b=None, o=2): return sosfilt(butter(o, a if b is None else [a, b], 'high' if b is None else 'band', fs=SR, output='sos'), x)
def lp(x, a, o=2): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
def env(a, w=480): return np.sqrt(np.convolve(a * a, np.ones(w) / w, 'same') + 1e-12)
def carga(p, tono=1., vel=1.): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-af', f'aresample={SR},asetrate={int(SR * tono)},aresample={SR},atempo={vel / tono:.4f}', '-f', 'f32le', '-']), np.float32).astype(float)
def aprieta(a, mx, vel, ini, fin):
    """corta de ini a fin (s, tiempo original), quita silencio de orillas y acorta las pausas; regresa audio y mapa de tiempo"""
    a = a.copy(); a[:int(ini / vel * SR)] = 0; a[int(fin / vel * SR):] = 0; e = env(a, 720); v = e > .006; i = np.where(v)[0]; p, q = max(i[0] - 480, 0), min(i[-1] + 1900, len(a)); tr = []; k = x = p; m = int(mx * SR)
    while x < q:
        if not v[x]:
            y = x
            while y < q and not v[y]: y += 1
            if y - x > m and y < q: h = m // 2; tr.append((k, x + h)); k = y - (m - h)
            x = y
        else: x += 1
    tr.append((k, q)); o = np.zeros(0); mp = []
    for a0, a1 in tr: s = a[a0:a1].copy(); n = 240; s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n); mp.append((a0 / SR, a1 / SR, len(o) / SR)); o = np.concatenate([o, s])
    def T(t):
        t = t / vel
        for a0, a1, b in mp:
            if t < a1: return b + max(t - a0, 0)
        return len(o) / SR
    return o, T
Z, fr = 0, []
for k, ar, co, esp, g, vel, mx in G:
    q = k[0]; W = json.load(open(R / f'voz/s01-jue-{ar}.json')); i, j = co or (0, len(W)); cor = lambda n: (W[n - 1]['t'] + W[n - 1]['d'] + W[n]['t']) / 2 + .06 if 0 < n < len(W) else (0 if n == 0 else 99)
    a, T = aprieta(carga(R / f'voz/s01-jue-{ar}.mp3', 1.055 if q == 't' else 1., vel), mx, vel, cor(i), cor(j)); t0 = Z + esp; Z = t0 + len(a) / SR
    fr.append(dict(id=k, q=q, t=round(t0, 3), d=round(len(a) / SR, 3), s=a, g=g, w=[dict(w=w['w'], t=round(t0 + T(w['t'] + .05), 3)) for w in W[i:j]]))
F = {x['id']: x for x in fr}; fin = lambda k: F[k]['t'] + F[k]['d']; pal = lambda k, i: F[k]['w'][i]['t']
b0 = F['t2']['t'] + .10; E = dict(b1=b0, b2=b0 + .52, b3=b0 + 1.03, b4=b0 + 1.72)  # cuatro, ni uno mas
E.update(corteB=pal('t1', 5) - .12, corteC=F['t2']['t'] - .30, ladra=E['b4'] + .92); E.update(corteD=E['ladra'] - .10, ladra2=fin('t3') - .04, corteE=F['c5']['t'] - .16, clic=fin('c5') + .22); E.update(detalle=E['clic'] + .10, zoom=pal('c6', 7) + .0, risa=fin('c7') + .02, viaje=F['c8']['t'] + .25, corteH=F['t6']['t'] - .10); E['abre'] = E['corteH'] + .10
E.update(corteI=fin('c9') + .62); E.update(asoma=E['corteI'] + .25, ladra3=E['corteI'] + .95, titulo=E['corteI'] + .12, logo=E['corteI'] + 1.25); E['dur'] = round(E['logo'] + 2.75, 2); D = E['dur']; N = int(D * SR); tt = np.arange(N) / SR
# --- oficina: cuarto chico, con alfombra; frente a frente
def cuarto(s, pre, cola=.10):
    n = int(.35 * SR); r = np.random.default_rng(s); h = f(r.standard_normal(n), 220) * np.exp(-np.arange(n) / SR / cola * 2.6); h = lp(h, 4200); h[:int(pre * SR)] = 0; h /= np.sqrt((h ** 2).sum()) / .38
    for d, g in ((.0031 + pre * .3, .26), (.0067, .20), (.0109, .15), (.0171, .10)): h[int((d + r.uniform(0, .001)) * SR)] += g * r.choice([-1, 1])
    return h
IL, IR = cuarto(1, .006), cuarto(2, .008)
def pon(p, t, s, g=1.):
    i = int(t * SR)
    if i < 0: s = s[-i:]; i = 0
    m = min(len(s), len(p) - i)
    if m > 0: p[i:i + m] += s[:m] * g
voz = {'c': np.zeros(N), 't': np.zeros(N)}
for x in fr: s = x['s'] / (np.sqrt((x['s'][env(x['s']) > .02] ** 2).mean()) + 1e-6) * .10 * x['g']; pon(voz[x['q']], x['t'], s)
def soplo(t, d, amp, a, b, q): n = int(d * SR); u = np.linspace(0, 1, n); pon(voz[q], t, f(rng.standard_normal(n), a, b) * np.sin(np.pi * u ** .55) ** 1.7 * amp)
soplo(F['t3']['t'] - .30, .26, .010, 500, 3200, 't'); soplo(F['c4']['t'] - .32, .26, .008, 900, 5600, 'c'); soplo(F['c8']['t'] - .34, .28, .010, 900, 5600, 'c')
ri = carga(A / 'audio/risa.flac', .80, .92); ri = ri[int(.64 / .92 * SR):int(1.52 / .92 * SR)]; ri = lp(ri, 5200) / (np.abs(ri).max() + 1e-6); n = len(ri); ri *= np.linspace(1, .35, n); ri[:300] *= np.linspace(0, 1, 300); ri[-900:] *= np.linspace(1, 0, 900); pon(voz['c'], E['risa'], ri, .135); E['risaf'] = E['risa'] + n / SR
fx = np.zeros((N, 2)); est = lambda p: np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.414
def ef(t, s, g=1., p=0.):
    i = int(t * SR); a = max(0, -i); i = max(i, 0); m = min(len(s) - a, N - i)
    if m > 0: fx[i:i + m] += s[a:a + m, None] * g * est(p)
def u_(d): return np.arange(int(d * SR)) / SR
def tic(fr_, d, br=.5, cl=3500): u = u_(d * 7); return (np.sin(2 * np.pi * fr_ * u) + .5 * np.sin(2 * np.pi * fr_ * 2.7 * u)) * np.exp(-u / d) + lp(rng.standard_normal(len(u)), cl) * np.exp(-u / d * 2) * br
def tela(d, a=700, b=5200): u = np.linspace(0, 1, int(d * SR)); return f(rng.standard_normal(len(u)), a, b) * np.sin(np.pi * u ** .6) ** 1.5
# boton de plastico: baja, y al soltar regresa con el resorte. Cada uno un poco distinto; nunca hay timbrazo
for i, k in enumerate(('b1', 'b2', 'b3', 'b4')):
    ap = .44 if k == 'b4' else .13; g = (1, .95, 1.06, 1.32)[i]; ef(E[k], tic(310 + 9 * i, .011, 1.3), .20 * g, .05); ef(E[k] + .004, tic(1850 + 60 * i, .0035, 1., 7000), .13 * g, .05); ef(E[k] + ap, tic(430, .008, 1., 5000), .075 * g, .05); ef(E[k] + ap + .002, tic(2300, .003, .8, 8000), .05 * g, .05); ef(E[k] - .07, tela(.08, 1200, 5000), .02, .1)
E['suelta4'] = E['b4'] + .44
la = carga(A / 'audio/ladrido.flac')[int(.31 * SR):]; la = la / np.abs(la).max(); la1 = la[:int(.62 * SR)] * np.r_[np.ones(int(.40 * SR)), np.linspace(1, 0, int(.62 * SR) - int(.40 * SR))]
lb = carga(A / 'audio/ladrido.flac', .965, 1.05)[int(.30 * SR):][:int(.55 * SR)]; lb = lb / np.abs(lb).max(); lb[-9000:] *= np.linspace(1, 0, 9000)
ef(E['ladra'], la1, .30, -.15); ef(E['ladra2'], lb, .24, -.12); ef(E['ladra3'], la1, .30, .35)
for k, n_, a in (('corteD', 5, -.3), ('corteI', 4, .3)):  # uñas en el patio
    for i in range(n_): ef(E[k] + .30 + i * .105 + rng.uniform(-.015, .015), tic(2600 + rng.uniform(-300, 300), .003, 1.2, 9000), .022, a)
# pasos del tecnico al llegar
for i in range(4): t = F['t1']['t'] - .35 + i * .50; ef(t, tic(92, .020, 1.4, 1800), .055, -.5 + .15 * i); ef(t + .05, tela(.09, 900, 4200), .016, -.5 + .15 * i)
E['llega'] = F['t1']['t'] - .35
# raton y rueda
for i in range(5): ef(E['corteE'] + .28 + i * .085, tic(900, .003, 1., 6000), .020, .35)
ef(E['clic'], tic(1300, .004, 1.2, 7000), .10, .35); ef(E['clic'] + .075, tic(1600, .003, 1., 8000), .05, .35)
# la rafaga que abre la planta
n = int(1.9 * SR); u = np.linspace(0, 1, n); raf = (lp(rng.standard_normal(n), 520) * 2.2 + f(rng.standard_normal(n), 1800, 7500) * .55 * (.6 + .4 * np.sin(u * 60) * np.sin(u * 23))) * np.sin(np.pi * u ** .62) ** 1.6; ef(E['abre'] - .25, raf, .040, .2)
# calle: rumor, chicharras que se callan un poco cuando se espera el timbre, y pajaros
cal = np.stack([lp(rng.standard_normal(N), 420, 1), lp(rng.standard_normal(N), 420, 1)], 1) * .0062
chi = f(rng.standard_normal(N), 5200, 7600, 3) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 47 * tt))) * (.5 + .5 * np.clip(np.sin(2 * np.pi * .31 * tt + 1), -.6, 1)); chi2 = f(rng.standard_normal(N), 4300, 5600, 3) * (.55 + .45 * np.sin(2 * np.pi * 61 * tt)) * (.5 + .5 * np.sin(2 * np.pi * .23 * tt + 3))
pa = carga(A / 'audio/pajaros.flac'); pa = f(pa, 1200) / np.abs(pa).max(); pj = np.zeros(N)
for t0 in np.arange(0, D, len(pa) / SR - .4): s = pa.copy(); m = int(.4 * SR); s[:m] *= np.linspace(0, 1, m); s[-m:] *= np.linspace(1, 0, m); pon(pj, t0, s)
def hueco(a, b, h): return 1 - h * np.clip((tt - a) / .10, 0, 1) * np.clip((b - tt) / .15, 0, 1)
of = np.clip((tt - E['corteE']) / .05, 0, 1) * np.clip((E['viaje'] - tt) / .7, 0, 1)  # dentro de la oficina la calle casi no se oye
nivel = (1 - .80 * of) * hueco(E['b4'] + .5, E['ladra'], .0); amb = cal * nivel[:, None] + (chi * .0050)[:, None] * nivel[:, None] * [1, .55] + (chi2 * .0042)[:, None] * nivel[:, None] * [.5, 1] + pj[:, None] * .020 * nivel[:, None] * [.7, 1]
air = (sum(np.sin(2 * np.pi * h * tt + i) * g for i, (h, g) in enumerate(((120, 1), (240, .4)))) * .0008 + lp(rng.standard_normal(N), 700, 1) * .0030) * of
def sala(x, p, seco=1., mojado=.30):
    a = est(p); d = int(abs(p) * .00045 * SR); L, Q = x * a[0], x * a[1]
    if p > 0: L = np.roll(L, d)
    else: Q = np.roll(Q, d)
    return np.stack([L * seco + fftconvolve(x, IL)[:N] * mojado, Q * seco + fftconvolve(x, IR)[:N] * mojado], 1)
def cuerpo(x, g): x = f(x, 85); x = np.tanh(x * 2.0) / 1.9; return x - lp(x, 260) * .12 + f(x, 2600, 6000, 1) * g
m = sala(cuerpo(voz['c'], .06), -.24) + sala(cuerpo(voz['t'], .18), .26, 1., .34) + fx + amb + air[:, None]; m *= np.clip((D - tt) / .5, 0, 1)[:, None] * np.clip(tt / .02, 0, 1)[:, None]
w = wave.open(str(out / 'cruda.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m * 1.3, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
FF = ['ffmpeg', '-v', 'error', '-y', '-i']; subprocess.run(FF + [str(out / 'cruda.wav'), '-af', 'acompressor=threshold=-20dB:ratio=2.2:attack=10:release=160,volume=5dB,alimiter=limit=0.8:level=0', str(out / 'p.wav')], check=True)
def lufs(p): return float(subprocess.run(['ffmpeg', '-i', str(p), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split()[0])
vol = -14 - lufs(out / 'p.wav')
for _ in range(3): subprocess.run(FF + [str(out / 'p.wav'), '-af', f'volume={vol:.2f}dB,alimiter=limit=0.70:level=0', str(out / 'mezcla.wav')], check=True); vol += -14 - lufs(out / 'mezcla.wav')
json.dump(dict(frases=[{k: v for k, v in x.items() if k not in 'sg'} for x in fr], ev={k: round(float(v), 3) for k, v in E.items()}), open(out / 'tiempos.json', 'w'), ensure_ascii=False, indent=1)
for x in fr: print(f"{x['t']:6.2f}-{x['t'] + x['d']:6.2f} {x['id']} {' '.join(w['w'] for w in x['w'])}")
print({k: round(float(v), 2) for k, v in E.items()}, lufs(out / 'mezcla.wav'))
