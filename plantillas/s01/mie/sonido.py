"""Voz de merolico, peltre, güiro, palmas y reloj de arena. python sonido.py <salida>  -> mezcla.wav y tiempos.json
La voz se corta por frases (G) y se le abre la entonacion con Praat (parselmouth) para que no suene leida."""
import json, subprocess, sys, wave, pathlib, numpy as np, parselmouth
from parselmouth.praat import call
from scipy.signal import butter, sosfilt, fftconvolve
A = pathlib.Path(__file__).resolve().parent; R = A.parents[2]; SR = 44100; rng = np.random.default_rng(9); out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True, parents=True)
# id, archivo, palabra ini, fin, espera, ganancia, subir (semitonos), abrir entonacion, ritmo
G = [('q1', '01', 0, 4, .22, 1.05, 1.5, 1.35, 1), ('ojo', '01', 4, 12, .34, 1, 1.5, 1.35, 1),
     ('toca', '02', 0, 4, .34, 1, 1, 1.5, 1), ('cambio', '02', 4, 12, .30, 1, 1, 1.5, 1), ('ama', '03', 0, 5, .50, 1.05, 1.6, 1.4, 1),
     ('grupo', '04', 0, 7, .62, .95, .6, 1.4, 1), ('cubre', '04', 7, 10, .16, 1, 2.2, 1.35, 1), ('pulgar', '05', 0, 5, .62, 1, .6, 1.5, 1), ('es', '05', 5, 9, .34, 1.05, 1.4, 1.6, 1),
     ('ahi', '06', 0, 4, .62, 1.05, 2, 1.45, 1), ('vuelta', '06', 4, 12, .24, 1.05, 2.4, 1.45, .97), ('q2', '07', 0, 4, .50, 1.05, 1.2, 1.3, .94),
     ('rojo', '08', 0, 2, 2.46, 1.15, 2.6, 1.5, .95), ('sabe', '09', 0, 6, .55, .92, 0, 1.4, 1), ('carne', '09', 6, 13, .42, .92, 0, 1.45, 1), ('fin', '10', 0, 8, 1.0, .9, -.6, 1.25, .97)]
def f(x, a, b=None, o=2): return sosfilt(butter(o, a if b is None else [a, b], 'high' if b is None else 'band', fs=SR, output='sos'), x)
def lp(x, a, o=2): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
def frase(ar, i0, i1, st, ab, rit):
    p = R / f'voz/s01-mie-{ar}'; a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{p}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32).astype(float); W = json.load(open(f'{p}.json')); D = .08
    e = np.sqrt(np.convolve(a * a, np.ones(300) / 300, 'same')); l0 = 0 if i0 == 0 else (W[i0 - 1]['t'] + W[i0 - 1]['d'] + D + W[i0]['t'] + D) / 2 - .02; l1 = len(a) / SR if i1 >= len(W) else (W[i1 - 1]['t'] + W[i1 - 1]['d'] + W[i1]['t']) / 2 + D
    v = np.where(e[int(l0 * SR):int(l1 * SR)] > .007)[0] + int(l0 * SR); x0, x1 = max(0, v[0] - 500), min(len(a), v[-1] + 1800); s = a[x0:x1].copy(); s[:300] *= np.linspace(0, 1, 300); s[-1500:] *= np.linspace(1, 0, 1500)
    S = parselmouth.Sound(s, SR); M = call(S, 'To Manipulation', .01, 70, 330); T = call(M, 'Extract pitch tier'); med = np.median([call(T, 'Get value at index', k + 1) for k in range(call(T, 'Get number of points'))])
    call(T, 'Formula', f'{med} * 2^({st}/12) * (self/{med})^{ab}'); call([T, M], 'Replace pitch tier')
    if rit != 1: DT = call(M, 'Extract duration tier'); call(DT, 'Add point', 0, 1 / rit); call([DT, M], 'Replace duration tier')
    y = call(M, 'Get resynthesis (overlap-add)').values[0]
    return y, [dict(w=w['w'], t=max(0, w['t'] + D - x0 / SR) / rit, d=w['d'] / rit) for w in W[i0:i1]]
T, F = 0, {}
for k, ar, i0, i1, esp, g, st, ab, rit in G:
    y, w = frase(ar, i0, i1, st, ab, rit); T += esp; F[k] = dict(t=T, d=len(y) / SR, y=y / np.sqrt((y ** 2).mean()) * .11 * g, w=[dict(w=x['w'], t=round(x['t'] + T, 3), d=round(x['d'], 3)) for x in w]); T += len(y) / SR
DUR = round(np.ceil((T + 2.3) * 30) / 30, 3); N = int(DUR * SR); json.dump(dict(dur=DUR, frases={k: dict(t=round(v['t'], 3), f=round(v['t'] + v['d'], 3), w=v['w']) for k, v in F.items()}), open(out / 'tiempos.json', 'w'), ensure_ascii=False, indent=0)
sys.path.insert(0, str(A)); sys.argv = ['x', str(out)]
import guion; E = guion.EV
voz = np.zeros(N); fx = np.zeros((N, 2)); tt = np.arange(N) / SR
for v in F.values(): i = int(v['t'] * SR); voz[i:i + len(v['y'])] += v['y']
voz = f(voz, 85); voz = np.tanh(voz * 3) / 2.6 + f(voz, 1800, 4200, 1) * .22
def pon(t, s, g=1, x=0):
    i = int(t * SR); m = min(len(s), N - i); p = np.clip(x / 5, -.7, .7)
    if m > 0 and i >= 0: fx[i:i + m] += np.stack([s[:m] * np.cos((p + 1) * np.pi / 4), s[:m] * np.sin((p + 1) * np.pi / 4)], 1) * 1.414 * g
def peltre(fr=1, golpe=1, cola=.09):  # lamina esmaltada: parciales que no son armonicos y muy cortos
    n = int(.6 * SR); u = np.arange(n) / SR; s = sum(a * np.sin(2 * np.pi * q * fr * u + rng.uniform(0, 6)) * np.exp(-u / (cola * c)) for q, a, c in ((610, .5, .5), (1130, .7, 1), (1790, .5, .9), (2680, .45, .8), (3940, .3, .6), (5320, .18, .4)))
    return (s * .5 + f(rng.standard_normal(n), 400, 5200) * np.exp(-u / .006) * 1.3 + np.sin(2 * np.pi * 105 * u) * np.exp(-u / .03) * 1.5 * golpe) * np.clip(u / .0006, 0, 1)
FR = dict(rojo=1, azul=1.12, amarillo=.9)
def roce(d, a=700, b=3200, g=1):
    n = int(d * SR); u = np.linspace(0, 1, n); return f(rng.standard_normal(n), a, b) * np.sin(np.pi * u) ** .8 * g * (1 + .3 * np.sin(2 * np.pi * 23 * u * d))
def palma():
    n = int(.25 * SR); u = np.arange(n) / SR; s = np.zeros(n)
    for r in (0, .009, .017): s += f(rng.standard_normal(n), 750, 3400) * np.where(u >= r, np.exp(-(u - r) / (.006 if r < .017 else .035)), 0)
    return s
def guiro(d, k):
    n = int(d * SR); s = np.zeros(n)
    for j in range(k):
        i = int(((j / k) ** 1.08) * (n - 900)); m = np.arange(900) / SR; s[i:i + 900] += (np.sin(2 * np.pi * 2300 * m) * .6 + rng.standard_normal(900) * .6) * np.exp(-m / .0035) * (.6 + .4 * j / k)
    return f(s, 900, 6500)
for t, c, x, g in E['baja']: pon(t, peltre(FR[c]), .085 * g, x)
for t, c, x in E['sube']: pon(t, peltre(FR[c] * 1.25, .1, .05), .032, x); pon(t, roce(.22, 500, 2600), .03, x)
for t, d, x0, x1 in E['llave']:
    pon(t, roce(d, 1800, 7500), .05, (x0 + x1) / 2)
    for q in np.linspace(0, d, int(d * 9)): n = int(.12 * SR); u = np.arange(n) / SR; pon(t + q, sum(np.sin(2 * np.pi * h * u) for h in (4870, 6630, 8210)) * np.exp(-u / .022), rng.uniform(.006, .016), x0 + (x1 - x0) * q / d)
for i, (t, d) in enumerate(E['cambios']):
    pon(t, roce(d, 380, 1900), .16, 0); pon(t + d - .02, peltre(1.05, .7, .05), .05, -1); pon(t + d + .015, peltre(.92, .7, .05), .05, 1)
    pon(t, guiro(d * .42, 13), .17, -1.4); pon(t + d * .5, guiro(d * .16, 6), .13, -1.4); pon(t + d * .75, guiro(d * .16, 6), .13, -1.4); pon(t + d * .5, palma(), .22, 1.2)
    if i % 2: pon(t + d * .75, palma(), .15, 1.2)
for t in E['carta']: n = int(.3 * SR); u = np.arange(n) / SR; pon(t, f(rng.standard_normal(n), 180, 2400) * np.exp(-u / .018), .19, .5); pon(t, np.sin(2 * np.pi * 150 * u) * np.exp(-u / .03), .1, .5)
for t in E['vuela']: pon(t, roce(.34, 300, 1800), .09, .5)
a, b = E['arena']; n = int((b - a) * SR); u = np.linspace(0, 1, n); s = f(rng.standard_normal(n), 3200, 9500) * (.75 + .25 * lp(rng.standard_normal(n), 30) * 12) * np.clip(np.minimum(u * 12, (1 - u) * 9), 0, 1); pon(a, s, .042)
for i, t in enumerate(np.arange(a + .3, b - .2, .52)): n = int(.05 * SR); u = np.arange(n) / SR; pon(t, np.sin(2 * np.pi * (1500 if i % 2 else 1850) * u) * np.exp(-u / .008), .05, .4)
pon(E['arena'][0] - .32, peltre(.6, .6, .03), .035)
for q in (0, .12, .24, .36): pon(E['reve'] + .1 + q, palma(), .15 - q * .1, 1 - q * 5)
pon(E['reve'] + .02, guiro(.42, 16), .15, -1.2)
pon(E['voltea'], roce(.3, 900, 5200), .06); n = int(.2 * SR); u = np.arange(n) / SR; pon(E['voltea'] + .5, f(rng.standard_normal(n), 300, 3500) * np.exp(-u / .012), .13)
ma = E['voltea'] + .74; n = int(.3 * SR); u = np.arange(n) / SR; pon(ma, f(rng.standard_normal(n), 180, 2400) * np.exp(-u / .018) + np.sin(2 * np.pi * 150 * u) * np.exp(-u / .03) * .5, .17)
for q, d, k in ((.62, .30, 11), (1.0, .11, 5), (1.2, .11, 5)): pon(ma + q, guiro(d, k), .21, -1.4)
pon(ma + 1.42, palma(), .17, 1.2); pon(ma + 1.42, peltre(1.1, .7, .09), .06)
# aire de puesto de mercado, muy abajo; se calla en la pausa para que solo quede la arena
amb = lp(rng.standard_normal(N), 700, 1) * .0035 + f(rng.standard_normal(N), 900, 2500, 1) * .0012; amb *= 3.6 * (1 + .25 * np.sin(2 * np.pi * .23 * tt)); amb *= 1 - .85 * np.clip((tt - E['arena'][0]) / .2, 0, 1) * np.clip((E['reve'] - tt) / .1, 0, 1)
ir = rng.standard_normal(int(.22 * SR)) * np.exp(-np.arange(int(.22 * SR)) / SR / .045); ir = f(ir, 250, 4500); ir[:int(.011 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
v2 = voz + fftconvolve(voz, ir)[:N] * .10; m = np.stack([v2 + amb, v2 + np.roll(amb, 700)], 1) + fx + np.stack([fftconvolve(fx[:, 0], ir)[:N], fftconvolve(fx[:, 1], ir[::-1] * 0 + np.roll(ir, 90))[:N]], 1) * .16
m *= np.clip((DUR - tt) / .35, 0, 1)[:, None]
with wave.open(str(out / 'c.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype(np.int16).tobytes())
C = 'acompressor=threshold=-19dB:ratio=2.2:attack=10:release=160,volume=5dB,alimiter=limit=0.8:level=0'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'c.wav'), '-af', C, str(out / 'p.wav')], check=True)
I = lambda q: float(subprocess.run(['ffmpeg', '-i', str(q), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split()[0])
g = -14 - I(out / 'p.wav')
for _ in range(3): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'p.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=0', '-ar', '44100', str(out / 'mezcla.wav')], check=True); L = I(out / 'mezcla.wav'); g += -14 - L
for k, v in F.items(): print(f"{v['t']:6.2f}-{v['t'] + v['d']:.2f} {k}: {' '.join(x['w'] for x in v['w'])}")
print('dur', DUR, 'LUFS', L)
