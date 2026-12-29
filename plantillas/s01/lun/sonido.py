"""Platica en la panaderia: dos voces en el mismo cuarto de azulejo, ambiente y efectos.  python sonido.py <trabajo>
Sale mezcla.wav y tiempos.json (frases y eventos en segundos; de ahi cuelga toda la imagen)."""
import json, subprocess, sys, wave, pathlib, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
R = pathlib.Path(__file__).resolve().parents[3]; SR = 48000; rng = np.random.default_rng(4); out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True, parents=True)
# (id, archivo, espera desde que acabo lo anterior [negativa = se enciman], ganancia, velocidad, pausa interna maxima)
G = [('e1', '01b', .30, 1, 1.03, .17), ('d1', '02a', .10, 1, 1.05, .16), ('e2', '03b', .30, .9, 1, .20), ('d2', '04a', -.10, 1.08, 1.04, .13),
     ('e3', '05a', .46, .92, .95, .2), ('d3', '06d', .84, .98, 1.02, .24), ('e4', '07b', .10, .95, 1.06, .10), ('e5', '08b', .30, 1, 1.03, .13),
     ('d4', '17a', -.02, .62, 1, .12), ('e6', '09a', -.10, 1, 1.0, .10), ('d5', '10d', .34, 1.05, 1.05, .1), ('e7', '11b', -.05, 1, 1.05, .20),
     ('d6', '12b', .50, .88, 1, .16), ('e8', '13c', .03, 1, 1.02, .22), ('d7', '14f', .50, .92, 1.02, .26), ('e9', '15d', 1.25, .95, .98, .34)]
def f(x, a, b=None, o=2): return sosfilt(butter(o, a if b is None else [a, b], 'high' if b is None else 'band', fs=SR, output='sos'), x)
def lp(x, a, o=2): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
def env(a, w=480): return np.sqrt(np.convolve(a * a, np.ones(w) / w, 'same') + 1e-12)
def lee(n, vel, q):
    tono = .965 if q == 'd' else 1.0  # el, un poco mas grave
    c = ['ffmpeg', '-v', 'error', '-i', str(R / f'voz/s01-lun-{n}.mp3'), '-ac', '1', '-ar', str(SR), '-af', f'asetrate={int(SR * tono)},aresample={SR},atempo={vel / tono:.4f}' if tono != 1 else f'aresample={SR},atempo={vel}', '-f', 'f32le', '-']
    c = [x for x in c if x]; c[c.index('-af') + 1] = f'aresample={SR},' + c[c.index('-af') + 1]
    return np.frombuffer(subprocess.check_output(c), np.float32).astype(float)
def aprieta(a, mx, vel):
    """quita silencio de orillas y acorta las pausas de lectura; regresa audio y mapa de tiempo original -> nuevo"""
    e = env(a, 720); v = e > .006; i = np.where(v)[0]; p, q = max(i[0] - 480, 0), min(i[-1] + 1900, len(a)); tr = []; k = p; m = int(mx * SR); x = p
    while x < q:
        if not v[x]:
            y = x
            while y < q and not v[y]: y += 1
            if y - x > m and y < q: h = m // 2; tr.append((k, x + h)); k = y - (m - h)
            x = y
        else: x += 1
    tr.append((k, q)); o = np.zeros(0); mp = []
    for a0, a1 in tr:
        s = a[a0:a1].copy(); n = 240; s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n); mp.append((a0 / SR, a1 / SR, len(o) / SR)); o = np.concatenate([o, s])
    def T(t):
        t = t / vel
        for a0, a1, b in mp:
            if t < a1: return b + max(t - a0, 0)
        return len(o) / SR
    return o, T
Z, fr = 0, []
for k, ar, esp, g, vel, mx in G:
    q = k[0]; a, T = aprieta(lee(ar, vel, q), mx, vel); W = json.load(open(R / f'voz/s01-lun-{ar}.json')); t0 = Z + esp; Z = t0 + len(a) / SR
    fr.append(dict(id=k, q=q, t=round(t0, 3), d=round(len(a) / SR, 3), s=a, g=g, w=[dict(w=w['w'], t=round(t0 + T(w['t'] + .06), 3)) for w in W]))
F = {x['id']: x for x in fr}; fin = lambda k: F[k]['t'] + F[k]['d']; pal = lambda k, i: F[k]['w'][i]['t']
E = dict(corteMesa=F['e3']['t'] - .16, rueda=fin('e3') + .10, corteP=F['e4']['t'] - .12, jarro1=pal('e4', 2) + .05, jarro2=pal('e4', 5) + .02, corteT=F['e5']['t'] - .14, tel=pal('e5', 1) + .25, corteQ=F['e6']['t'] - .10, papel1=pal('e6', 3) + .10, papel2=pal('e6', 6) + .10,
         corteJ=F['d5']['t'] - .16, corteC=pal('d7', 1) - .10, corteM=F['e9']['t'] - .30, talla=pal('e9', 4), toma=fin('e9') + .52)
E['sale'] = E['toma'] + .14; E['etiqueta'] = E['sale'] + 1.12; E['dur'] = round(E['etiqueta'] + 3.6, 2); D = E['dur']; N = int(D * SR); tt = np.arange(N) / SR
# --- cuarto: rebotes cortos y brillantes de azulejo, distintos en cada oido
def cuarto(s, pre, cola=.17):
    n = int(.55 * SR); r = np.random.default_rng(s); h = f(r.standard_normal(n), 250) * np.exp(-np.arange(n) / SR / cola * 2.2); h = lp(h, 6500); h[:int(pre * SR)] = 0; h /= np.sqrt((h ** 2).sum()) / .55
    for d, g in ((.0047 + pre * .3, .34), (.0083, .28), (.0131, .22), (.0192, .17), (.0271, .13)): h[int((d + r.uniform(0, .0012)) * SR)] += g * r.choice([-1, 1])
    return h
IL, IR = cuarto(1, .009), cuarto(2, .011)
def pon(p, t, s, g=1.):
    i = int(t * SR)
    if i < 0: s = s[-i:]; i = 0
    m = min(len(s), len(p) - i)
    if m > 0: p[i:i + m] += s[:m] * g
voz = {'e': np.zeros(N), 'd': np.zeros(N)}
for x in fr:
    s = x['s'] / (np.sqrt((x['s'][env(x['s']) > .02] ** 2).mean()) + 1e-6) * .10 * x['g']; pon(voz[x['q']], x['t'], s)
def soplo(t, d, amp, a, b, q): n = int(d * SR); u = np.linspace(0, 1, n); pon(voz[q], t, f(rng.standard_normal(n), a, b) * np.sin(np.pi * u ** .55) ** 1.7 * amp)
soplo(F['d3']['t'] - .34, .28, .010, 500, 3200, 'd'); soplo(F['d5']['t'] - .28, .24, .012, 500, 3400, 'd'); soplo(F['d6']['t'] - .36, .30, .012, 450, 3000, 'd'); soplo(F['d7']['t'] - .50, .42, .020, 400, 2600, 'd'); soplo(F['e9']['t'] - .34, .28, .009, 900, 5600, 'e')
fx = np.zeros((N, 2)); est = lambda p: np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.414
def ef(t, s, g=1., p=0.):
    i = int(t * SR); a = max(0, -i); i = max(i, 0); m = min(len(s) - a, N - i)
    if m > 0: fx[i:i + m] += s[a:a + m, None] * g * est(p)
def u_(d): return np.arange(int(d * SR)) / SR
def metal(fr_, d, a=1.): u = u_(d * 5); return sum(np.sin(2 * np.pi * fr_ * k * u + i) * np.exp(-u / d * (1 + .5 * i)) * g for i, (k, g) in enumerate(((1, 1), (2.76, .6), (5.4, .35), (8.9, .2)))) * a
def golpe(fr_, d, br=.5): u = u_(d * 6); return np.sin(2 * np.pi * fr_ * u * (1 - .15 * np.minimum(u / d, 1))) * np.exp(-u / d) + lp(rng.standard_normal(len(u)), 2500) * np.exp(-u / d * 2.2) * br
def tela(d, a=700, b=5200): u = np.linspace(0, 1, int(d * SR)); return f(rng.standard_normal(len(u)), a, b) * np.sin(np.pi * u ** .6) ** 1.5
# cortina metalica: ya viene subiendo en el cuadro 0
u = u_(1.75); k = u / 1.75; v = 17 * (1 - .55 * k); fase = np.cumsum(v) / SR; dien = np.zeros(len(u)); dien[np.where(np.diff(np.floor(fase)) > 0)[0]] = 1
cor = fftconvolve(dien * rng.uniform(.6, 1.2, len(u)), metal(430, .010) + metal(1130, .010) * .6)[:len(u)] * .10 + f(rng.standard_normal(len(u)), 180, 1800) * .05 * (.6 + .4 * np.sin(2 * np.pi * fase))
cor *= np.clip((1.75 - u) / .25, 0, 1) * np.clip(u / .03, 0, 1) * (1 - .55 * np.clip((u - .15) / .4, 0, 1)); ef(0, cor, .55, -.1); ef(1.72, golpe(95, .05), .11); ef(1.73, metal(610, .05), .025, -.1)
E['cortina'] = 1.72
def pasos(t, n, dt, p0, p1, g=.035):
    for i in range(n): p = p0 + (p1 - p0) * i / max(n - 1, 1); ef(t + i * dt + rng.uniform(-.015, .015), golpe(88 + rng.uniform(-8, 8), .022, 1.1), g * rng.uniform(.8, 1.1), p); ef(t + i * dt + .07, tela(.06, 1200, 4500), g * .35, p)
E['entra'] = fin('e1') - .55; pasos(E['entra'], 4, .47, .75, .35); E['camina2'] = F['d5']['t'] + .15; pasos(E['camina2'], 4, .56, .7, .2, .026)
# rodillo que se va solo
u = u_(1.05); ve = np.interp(u, [0, .12, .8, 1.05], [0, 1, .45, 0]); fa = np.cumsum(ve * 7.5) / SR; ef(E['rueda'], (lp(rng.standard_normal(len(u)), 420) * .5 + lp(rng.standard_normal(len(u)), 1400) * .12 * (1 + np.sin(2 * np.pi * fa))) * ve, .16, .1); ef(E['rueda'] + 1.0, golpe(230, .02), .05, .2)
for t, p in ((E['jarro1'], -.35), (E['jarro2'], .0)): ef(t - .10, tela(.16), .05, p); ef(t, golpe(170, .03, .8), .10, p); ef(t + .012, metal(1480, .035), .030, p); ef(t + .10, metal(2150, .02), .012, p)
def vib(t, d, p, g=.05): u = u_(d); ef(t, (np.sign(np.sin(2 * np.pi * 158 * u)) * .5 + np.sin(2 * np.pi * 158 * u)) * np.clip(np.minimum(u, d - u) * 40, 0, 1), g * .5, p)
ef(E['tel'], golpe(150, .03, .8), .10, .3); vib(E['tel'] + .22, .20, .3); vib(E['tel'] + .50, .20, .3); u = u_(.5)
for i, n_ in enumerate((1175, 1568)): u = u_(.5); ef(E['tel'] + .22 + i * .11, np.sin(2 * np.pi * n_ * u) * np.exp(-u / .09) * np.clip(u * 300, 0, 1), .022, .3)
for t, p in ((E['papel1'], -.3), (E['papel2'], .25)): ef(t - .16, tela(.14, 1800, 9000), .05, p); ef(t, tela(.07, 1500, 8000), .09, p); ef(t + .01, golpe(240, .012, 1), .035, p)
# el mandil se descuelga y el gancho se queda meciendose
ef(E['toma'] - .25, tela(.3), .035, .2); ef(E['toma'], tela(.35, 500, 4200), .10, .2); ef(E['sale'], metal(930, .09), .055, .15); ef(E['sale'] + .03, tela(.5, 400, 3800), .09, .35)
for i in range(7): ef(E['sale'] + .30 + i * .335, metal(1210 + 40 * (i % 2), .028), .030 * .74 ** i, .15)
ef(E['etiqueta'] + .23, metal(1050, .06), .05, .15); ef(E['etiqueta'] + .24, golpe(260, .018, 1.2), .06, .15); ef(E['etiqueta'] + .40, golpe(230, .014, 1.2), .022, .15)
ef(E['etiqueta'] + .78, golpe(310, .016, 1.1), .05, .2)
pasos(E['toma'] - 1.45, 3, .30, .1, .6, .03); pasos(E['sale'] + .35, 3, .5, .5, .9, .022)
# ambiente: refrigerador que sube en los silencios, calle lejana, pajaros de mañana
hum = sum(np.sin(2 * np.pi * h * tt + i) * g for i, (h, g) in enumerate(((60, .5), (120, 1), (180, .35), (240, .3), (360, .12)))) * (1 + .12 * np.sin(2 * np.pi * .7 * tt)) * .0042 + lp(rng.standard_normal(N), 300) * .012
sil = np.ones(N)
for a, b in ((fin('e3') + .15, F['d3']['t'] - .15), (fin('d7') + .12, F['e9']['t'] - .2)): sil += 1.5 * np.clip((tt - a) / .3, 0, 1) * np.clip((b - tt) / .15, 0, 1)
cal = np.stack([lp(rng.standard_normal(N), 700, 1) * .0035, lp(rng.standard_normal(N), 700, 1) * .0035], 1)
for t0 in np.concatenate([np.arange(1.9, D, 3.7) + rng.uniform(-.8, .8, len(np.arange(1.9, D, 3.7)))]):
    for j in range(rng.integers(2, 5)): u = u_(.09); ef(t0 + j * .14, np.sin(2 * np.pi * np.cumsum(3300 + 900 * np.sin(np.pi * u / .09) + 200 * j) / SR) * np.sin(np.pi * u / .09), .0042, -.8)
def sala(x, p, seco=1., mojado=.34):
    a = est(p); d = int(abs(p) * .00045 * SR); L, Q = x * a[0], x * a[1]
    if p > 0: L = np.roll(L, d)
    else: Q = np.roll(Q, d)
    return np.stack([L * seco + fftconvolve(x, IL)[:N] * mojado, Q * seco + fftconvolve(x, IR)[:N] * mojado], 1)
def cuerpo(x, g): x = f(x, 85); x = np.tanh(x * 2.0) / 1.9; return x - lp(x, 260) * .12 + f(x, 2600, 6000, 1) * g
m = sala(cuerpo(voz['e'], .06), -.26) + sala(cuerpo(voz['d'], .16), .30, 1., .40)
m += fx + np.stack([fftconvolve(fx[:, 0], IL)[:N], fftconvolve(fx[:, 1], IR)[:N]], 1) * .40 + cal + (hum * sil)[:, None]; m *= np.clip((D - tt) / .6, 0, 1)[:, None]
w = wave.open(str(out / 'cruda.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m * 1.3, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
FF = ['ffmpeg', '-v', 'error', '-y', '-i']; subprocess.run(FF + [str(out / 'cruda.wav'), '-af', 'acompressor=threshold=-20dB:ratio=2.2:attack=10:release=160,volume=5dB,alimiter=limit=0.8:level=0', str(out / 'p.wav')], check=True)
def lufs(p): return float(subprocess.run(['ffmpeg', '-i', str(p), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split()[0])
vol = -14 - lufs(out / 'p.wav')
for _ in range(3): subprocess.run(FF + [str(out / 'p.wav'), '-af', f'volume={vol:.2f}dB,alimiter=limit=0.82:level=0', str(out / 'mezcla.wav')], check=True); vol += -14 - lufs(out / 'mezcla.wav')
json.dump(dict(frases=[{k: v for k, v in x.items() if k not in 'sg'} for x in fr], ev={k: round(float(v), 3) for k, v in E.items()}), open(out / 'tiempos.json', 'w'), ensure_ascii=False, indent=1)
for x in fr: print(f"{x['t']:6.2f}-{x['t'] + x['d']:6.2f} {x['q']} {' '.join(w['w'] for w in x['w'])}")
print({k: round(float(v), 2) for k, v in E.items()}, lufs(out / 'mezcla.wav'))
