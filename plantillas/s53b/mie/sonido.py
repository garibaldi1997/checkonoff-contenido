"""Voz recortada con pausas, amanecer (pajaros, grillos, viento), pasos, puerta, papel, letrero y chicharra. python sonido.py <salida>
Saca mezcla.wav y tiempos.json; los pasos salen de pasos.json (los escribe reel.py con la captura)."""
import json, subprocess, sys, wave, pathlib, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
R = pathlib.Path(__file__).resolve().parents[3]; SR = 44100; rng = np.random.default_rng(710); out = pathlib.Path(sys.argv[1]); VEL = 1.10
# id, archivo, palabra ini, fin, espera desde lo anterior
G = [('siete', '01', 0, 2, .36), ('entra', '02', 0, 3, .50), ('camina', '02', 3, 6, .42), ('saluda', '02', 6, 7, .60), ('nadie', '03', 0, 4, .66), ('demas', '03', 4, 8, .36),
     ('dia2', '04', 0, 6, .62), ('cafe', '04', 6, 9, .40), ('veinte', '05', 0, 10, .52), ('punt', '05', 10, 12, .42),
     ('diez', '06', 0, 4, .50), ('dias', '06', 10, 19, .36), ('jefe', '07b', 0, 7, .52), ('ahi', '07b', 7, 11, .50), ('asi', '08', 0, 14, .56)]
def f(x, a, b=None, o=3): return sosfilt(butter(o, a if b is None else [a, b], 'high' if b is None else 'band', fs=SR, output='sos'), x)
def lp(x, a, o=3): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
def lee(n):
    VEL = 1.03 if n == '07b' else 1.10  # la linea del jefe va mas despacio para que se entienda
    a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(R / f'voz/s53b-mie-{n}.mp3'), '-ac', '1', '-ar', str(SR), '-af', f'atempo={VEL}', '-f', 'f32le', '-']), np.float32).astype(float); return a, [(w['w'], w['t'] / VEL, w['d'] / VEL) for w in json.load(open(R / f'voz/s53b-mie-{n}.json'))]
def corte(a, W, i, j):
    e = np.sqrt(np.convolve(a * a, np.ones(220) / 220, 'same')) > .008; l0 = 0 if i == 0 else int((W[i - 1][1] + W[i - 1][2] + .10) * SR); l1 = len(a) if j >= len(W) else int((W[j][1] + .02) * SR); v = np.where(e[l0:l1])[0] + l0; x0, x1 = max(v[0] - 500, l0), min(v[-1] + 2600, len(a)); s = a[x0:x1].copy(); s[:300] *= np.linspace(0, 1, 300); s[-2000:] *= np.linspace(1, 0, 2000); return s, x0 / SR
T, fr = 0, {}
for k, ar, i, j, esp in G: a, W = lee(ar); s, x0 = corte(a, W, i, j); T += esp; fr[k] = dict(t=T, d=len(s) / SR, s=s, w=[(w, round(T + t + .06 - x0, 3)) for w, t, _ in W[i:j]]); T += len(s) / SR
F = {k: (v['t'], v['t'] + v['d']) for k, v in fr.items()}; w = lambda k, i: fr[k]['w'][i][1]
E = dict(puerta=.05, saludo=F['saluda'][0] - .30, B=F['entra'][1] + .16, C=F['saluda'][0] - .62, D=F['nadie'][0] - .22, voltean=F['demas'][0] - .05, dia2=F['dia2'][0] - .30, cafe=F['cafe'][0] - .22, veinte=F['veinte'][0] - .28, ficha=F['diez'][0] - .12, jefe=F['jefe'][0] - .30, ahi=F['ahi'][0] - .05, letrero=F['asi'][0] - .34, giro=w('asi', 7) - .10, fin=F['asi'][1] + .22, dur=F['asi'][1] + 2.75); DUR = round(E['dur'], 2); E['dur'] = DUR
N = int(DUR * SR); tt = np.arange(N) / SR; E = {k: float(v) for k, v in E.items()}; json.dump(dict(frases={k: dict(t=round(v['t'], 3), d=round(v['d'], 3), w=v['w']) for k, v in fr.items()}, ev={k: round(v, 3) for k, v in E.items()}), open(out / 'tiempos.json', 'w'), ensure_ascii=False, indent=1)
for k, v in fr.items(): print(f"{v['t']:6.2f} {v['d']:.2f} {' '.join(x[0] for x in v['w'])}")
print({k: round(v, 2) for k, v in E.items()})
def reverb(d, tau, a): n = int(d * SR); r = lp(rng.standard_normal((n)), a) * np.exp(-np.arange(n) / SR / tau); r[:int(.012 * SR)] = 0; return r / np.sqrt((r ** 2).sum())
sala, afuera = reverb(1.1, .26, 3800), reverb(1.6, .42, 2500); seco, nave, ext = np.zeros(N), np.zeros(N), np.zeros((N, 2)); voz = np.zeros(N)
def pon(b, t, s, g=1.):
    i = int(t * SR); a = max(-i, 0); m = min(len(s), N - i)
    if m > a: b[i + a:i + m] += s[a:m] * g
for v in fr.values(): pon(voz, v['t'], v['s'] / np.sqrt((v['s'] ** 2).mean()) * .115)
voz = f(voz, 75); voz = np.tanh(voz * 2) / 1.85; voz += lp(voz, 210, 1) * .22
# amanecer
def pajaro(tipo):
    r = rng; o = []
    if tipo == 0:  # silbido de dos notas
        for a, b, d in ((3300, 2850, .16), (2500, 2620, .26)): u = np.linspace(0, 1, int(d * SR)); o += [np.sin(2 * np.pi * np.cumsum(a + (b - a) * u + 25 * np.sin(2 * np.pi * 26 * u * d)) / SR) * np.sin(np.pi * u) ** .7, np.zeros(int(.05 * SR))]
    if tipo == 1:  # trino
        for i in range(r.integers(5, 10)): d = .045; u = np.linspace(0, 1, int(d * SR)); o += [np.sin(2 * np.pi * np.cumsum(4300 + 900 * np.sin(np.pi * u) - i * 60) / SR) * np.sin(np.pi * u), np.zeros(int(.022 * SR))]
    if tipo == 2:  # gorrion: pio pio
        for i in range(r.integers(2, 5)): d = .07; u = np.linspace(0, 1, int(d * SR)); o += [np.sin(2 * np.pi * np.cumsum(3000 + 2300 * np.exp(-((u - .35) / .22) ** 2)) / SR) * np.sin(np.pi * u) ** .8, np.zeros(int(r.uniform(.09, .16) * SR))]
    return np.concatenate(o)
def dens(t): return 1.0
t = .1
while t < DUR - .4:
    s = pajaro(rng.integers(0, 3)) * rng.uniform(.25, 1); p = rng.uniform(.1, .9)
    q = np.zeros(N); pon(q, t, s); ext[:, 0] += q * (1 - p); ext[:, 1] += q * p; t += rng.uniform(.35, 1.25)
for c in (0, 1): ext[:, c] = ext[:, c] * .45 + fftconvolve(ext[:, c], afuera)[:N] * .75
ext = np.stack([lp(ext[:, c], 5200, 2) for c in (0, 1)], 1) * .040
gr = np.sin(2 * np.pi * 4350 * tt) * (np.clip(np.sin(2 * np.pi * 27 * tt), 0, 1) ** 2) * (np.sin(2 * np.pi * 1.55 * tt) > .1); gr = lp(f(gr, 2500), 6000) * .006 * np.clip(1.25 - tt / 9, .25, 1)
vi = np.stack([lp(f(rng.standard_normal(N), 90), 520, 2) * (1 + .5 * np.sin(2 * np.pi * .13 * tt + c)) for c in (0, 1.1)], 1) * .016; zumb = (np.sin(2 * np.pi * 120 * tt) + .4 * np.sin(2 * np.pi * 240 * tt + 1)) * .0022
# pasos
def paso(p, fz=1.):
    n = int(.16 * SR); u = np.arange(n) / SR; s = np.sin(2 * np.pi * (95 + 30 * p) * u * (1 - u * 1.2)) * np.exp(-u / .022) + f(rng.standard_normal(n), 700, 3200, 2) * np.exp(-u / .012) * .55; n2 = int(.05 * SR); s[n2:] += .35 * (f(rng.standard_normal(n - n2), 1500, 5000, 2) * np.exp(-np.arange(n - n2) / SR / .018)); return s * fz
P = out / 'pasos.json'
for t, g, p in (json.load(open(P)) if P.exists() else []): pon(nave, t, paso(p), g * .085)
# puerta: pestillo, bisagra
def golpe(fr_, d, a=1., ru=.6): n = int(max(d * 7, .05) * SR); u = np.arange(n) / SR; return (np.sin(2 * np.pi * fr_ * u) * np.exp(-u / d) + f(rng.standard_normal(n), 900, 6000, 2) * np.exp(-u / (d * .3)) * ru) * a
def bisagra(d): u = np.linspace(0, 1, int(d * SR)); fr_ = 420 + 260 * u + 60 * np.sin(17 * u); s = np.sign(np.sin(2 * np.pi * np.cumsum(fr_) / SR)) * (np.sin(np.pi * u) ** 1.2) * (.5 + .5 * np.sin(2 * np.pi * 31 * u) ** 2); return f(s, 700, 3200, 2)
pon(nave, E['puerta'], golpe(260, .018), .30); pon(nave, E['puerta'] + .06, golpe(170, .03), .22); pon(nave, E['puerta'] + .12, bisagra(.8), .020)
for k in ('dia2', 'veinte'): pon(nave, E[k] - .06, golpe(170, .03), .24); pon(nave, E[k] + .02, bisagra(.45), .014)
# sorbo de cafe
u = np.linspace(0, 1, int(.34 * SR)); pon(seco, E['cafe'] + 1.28, f(rng.standard_normal(len(u)), 1800, 6500, 2) * np.sin(np.pi * u) ** .7 * (.4 + .6 * np.abs(np.sin(2 * np.pi * 14 * u))), .030)
# papel del jefe
def papel(d): u = np.linspace(0, 1, int(d * SR)); e = np.clip(np.convolve(rng.random(len(u)) > .9985, np.exp(-np.arange(900) / 220), 'same'), 0, 1.5) + .12; return f(rng.standard_normal(len(u)), 1500, 9000, 2) * e * np.sin(np.pi * u) ** .5
for x, d in ((.0, .30), (2.12, .32), (2.62, .30)): pon(seco, E['jefe'] + x, papel(d), .055)
# contador de la ficha: clics de reloj checador
for x in np.linspace(0, 1, 12) ** .8: pon(seco, w('dias', 0) + .1 + x * 1.9, golpe(1500, .004, .5), .035)
# segundero
for t in np.arange(.5, DUR, 1.): pon(nave, t, golpe(2300, .003, .8), .020 if E['letrero'] < t else .010)
# letrero que se voltea y chicharra de entrada
pon(nave, E['giro'], golpe(900, .010), .10); pon(nave, E['giro'] + .30, golpe(340, .022), .30); pon(nave, E['giro'] + .33, golpe(1250, .014), .14); pon(nave, E['giro'] + .42, golpe(420, .015), .10)
t0 = E['fin'] - .02; n = int(.95 * SR); u = np.arange(n) / SR; z = np.sign(np.sin(2 * np.pi * 118 * u)) * .6 + np.sign(np.sin(2 * np.pi * 236.7 * u)) * .4; z = f(z, 380, 2600, 2) * np.clip(u / .012, 0, 1) * np.clip((.95 - u) / .05, 0, 1) * (1 + .15 * np.sin(2 * np.pi * 29 * u)); pon(nave, t0, z, .060)
# pizzicato: cuerda pulsada, comico y discreto
def pizz(m, d=.8):
    fr_ = 440 * 2 ** ((m - 69) / 12); L = int(SR / fr_); b = lp(rng.uniform(-1, 1, L * 2), 2400, 1)[L:]; o = []; n = int(d * SR)
    while len(o) * L < n: o.append(b); b = (b * .5 + np.roll(b, 1) * .5) * .982
    s = np.concatenate(o)[:n]; return s / np.abs(s).max() * np.exp(-np.arange(n) / SR / .24)
mus = np.zeros(N)
def frase(t0, t1, notas, dt):
    t, i = t0, 0
    while t < t1: 
        if notas[i % len(notas)] is not None: pon(mus, t, pizz(notas[i % len(notas)]), .9 if i % 4 == 0 else .6)
        t += dt; i += 1
frase(E['B'] - .02, E['C'], [45, None, 52, None, 48, None, 52, 50], .30); frase(E['dia2'] + .05, E['cafe'] - .1, [45, 52, 48, 52, 47, 53, 50, 53], .27); frase(E['veinte'] + .05, E['ficha'] - .3, [45, 52, 57, 52, 48, 52, 57, 52, 47, 53, 56, 53], .23); frase(E['ficha'], E['jefe'] - .5, [45, None, 57, 52, None, 57, 48, None], .23)
pon(mus, E['punt_'] if 'punt_' in E else F['punt'][1] + .08, pizz(57, 1.2) + pizz(45, 1.2) * .8, .9); pon(mus, F['ahi'][1] + .12, pizz(44, 1.4) + pizz(51, 1.4) * .5, .9); pon(mus, F['nadie'][1] + .05, pizz(44, 1.), .8)
mus = mus + fftconvolve(mus, sala)[:N] * .35
nave = nave + fftconvolve(nave, sala)[:N] * .55; seco = seco + fftconvolve(seco, sala)[:N] * .15; vz = voz + fftconvolve(voz, sala)[:N] * .035
e = np.sqrt(np.convolve(voz ** 2, np.ones(4000) / 4000, 'same')); duck = 1 - .35 * np.clip(e / .08, 0, 1)
m = np.stack([vz + (nave + seco) * .95 + mus * .050 * duck + (gr + zumb) + (ext[:, c] + vi[:, c]) * duck for c in (0, 1)], 1); m *= (np.clip((DUR - tt) / .5, 0, 1) * np.clip(tt / .03, 0, 1))[:, None]
with wave.open(str(out / 'c.wav'), 'wb') as W_: W_.setnchannels(2); W_.setsampwidth(2); W_.setframerate(SR); W_.writeframes((np.clip(m * 1.3, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'c.wav'), '-af', 'acompressor=threshold=-20dB:ratio=2:attack=12:release=180,volume=4dB,alimiter=limit=0.8:level=0', str(out / 'p.wav')], check=True)
r = subprocess.run(['ffmpeg', '-i', str(out / 'p.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(r.rsplit('I:', 1)[1].split()[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'p.wav'), '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:level=0', '-ar', '44100', str(out / 'mezcla.wav')], check=True); print('entrada', I)
