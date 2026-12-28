"""Ambiente de cena, campanadas y uvas rodando (sin música): python sonido.py <sal>  -> mezcla.wav"""
import json, pathlib, subprocess, sys, wave, numpy as np
sal = pathlib.Path(sys.argv[1]); T = json.load(open(sal / 'tiempos.json')); z = T['desde']; T = {k: v if k in ('desde', 'cam', 'sub') else [[y - z for y in x] for x in v] if k == 'frases' else [x - z for x in v] if isinstance(v, list) else v - z for k, v in T.items()}; SR = 44100; D = T['dur']; n = int(SR * D); rng = np.random.default_rng(31); R = pathlib.Path(__file__).resolve().parents[3]
tt = lambda d: np.arange(int(d * SR)) / SR
def banda(x, a, b): # filtro suave por FFT
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F / np.sqrt(1 + (a / np.maximum(f, 1)) ** 6) / np.sqrt(1 + (f / b) ** 6), len(x))
def pon(o, b, t, v=1., pan=0.):
    a = int(t * SR)
    if 0 <= a < n: m = min(len(b), n - a); o[0, a:a + m] += b[:m] * v * np.sqrt((1 - pan) / 2) * 1.414; o[1, a:a + m] += b[:m] * v * np.sqrt((1 + pan) / 2) * 1.414
seco, sala = np.zeros((2, n)), np.zeros((2, n)) # sala = lo que lleva eco
def campana(f=98, d=7.):
    t = tt(d); o = sum(a * np.sin(2 * np.pi * f * k * t + p) * np.exp(-t * q) for k, a, q, p in [(1, .8, .55, 0), (2, 1, .8, .4), (2.4, .7, 1.1, 1), (3, .4, 1.5, 0), (4, .55, 1.7, 2), (5.33, .28, 2.6, 1), (6.7, .18, 3.6, 0), (8.1, .12, 5, 2)])
    g = banda(rng.standard_normal(len(t)), 300, 3000) * np.exp(-t * 60) * .5; return (o * (1 + .06 * np.sin(2 * np.pi * 1.3 * t)) + g) * np.minimum(1, t / .003) * .3
for i, c in enumerate(T['camp']): pon(sala, campana(), c, .62, -.15)
def toque(f, d=.12, br=1.): t = tt(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) + .25 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 45 / br)
def sordo(d=.07): t = tt(d); return (np.sin(2 * np.pi * np.cumsum(np.linspace(230, 120, len(t))) / SR) + .4 * banda(rng.standard_normal(len(t)), 200, 1800)) * np.exp(-t * 60)
def rodar(d, a=180, b=1400): # uva sobre loza o mantel: retumbo irregular
    t = tt(d); x = banda(rng.standard_normal(len(t)), a, b); m = .55 + .45 * np.sin(2 * np.pi * np.cumsum(np.linspace(17, 6, len(t))) / SR + rng.random() * 6); return x * m * np.sin(np.pi * np.minimum(1, t / d) ** .55) ** 1.2
for c in T['camp']:
    for k in range(2):
        t = c + .1 + k * .1; pon(seco, rodar(.42, 500, 3800), t, .2, .15); pon(seco, toque(1750 + rng.random() * 500), t + .38, .06, .2); pon(seco, sordo(), t + .47, .3, .25); pon(seco, rodar(.55, 90, 600), t + .5, .3, .3)
    for k in range(9): pon(seco, toque(2100 + rng.random() * 1500, .1, .7), c + .03 + rng.random() * .25, .022, rng.random() - .5) # tiembla la loza
    pon(seco, banda(rng.standard_normal(int(.38 * SR)), 900, 6000) * np.sin(np.pi * tt(.38) / .38) ** 2, c + .06, .09, .1) # tarjeta que se desliza
# el plato llega a la mesa
pon(seco, sordo(.12), .02, .6); pon(seco, toque(1250, .3, 3), .03, .09); pon(seco, rodar(.5, 400, 3000), .0, .22)
for k in range(12): pon(seco, sordo(.05), .05 + rng.random() ** 1.5 * .6, .08, rng.random() - .5)
for k in range(48): t = T['cuenta'][0] + k / 47 * (T['cuenta'][1] - T['cuenta'][0]) + .29; pon(seco, toque(1500 + 90 * (k % 8), .1, .8), t, .06, -.3 + .1 * (k // 8)); pon(seco, sordo(.05), t, .17)
pon(seco, rodar(.5, 500, 3800), .8, .24, .15); pon(seco, toque(1900, .12), 1.22, .07, .2); pon(seco, toque(2050, .1), 1.4, .04, .2); pon(seco, rodar(.45, 500, 3400), 1.5, .2, .1) # la uva que se asoma
def tropel(t0, d, m, v): # 80 uvas
    for k in range(m):
        t = t0 + rng.random() * .7; e = d * (.7 + .3 * rng.random()); pon(seco, rodar(e, 80, 750), t, v * .1, rng.random() * 1.4 - .7)
    for k in range(m * 3): u = rng.random() ** .8; pon(seco, sordo(.05), t0 + .5 + u * d * 1.05, v * (.05 + .13 * rng.random()), rng.random() * 1.2 - .6)
tropel(T['junta'], 1.7, 46, 1.); tropel(T['reparte'], 1.9, 46, 1.)
for k in range(46): u = rng.random(); pon(seco, toque(1500 + rng.random() * 1100, .1, .9), T['reparte'] + 1.7 + u * 1.0, .03 + .03 * rng.random(), (-1) ** k * .5)
for c in (T['tarjeta80'], T['tarjetaFin']): pon(seco, banda(rng.standard_normal(int(.4 * SR)), 700, 5000) * np.sin(np.pi * tt(.4) / .4) ** 2, c, .1); pon(seco, sordo(.09), c + .5, .5)
# soplido y pabilo
t = tt(.55); pon(seco, banda(rng.standard_normal(len(t)), 350, 2600) * np.sin(np.pi * (t / .55) ** .6) ** 1.5, T['apaga'] - .32, .34, -.5); t = tt(.9); pon(seco, banda(rng.standard_normal(len(t)), 3500, 9000) * np.exp(-t * 6), T['apaga'] + .1, .05, -.5)
# murmullo lejano: voces sintéticas del repo al revés, encimadas y tapadas por la pared (no se entiende ninguna palabra)
fu = [R / f'voz/{x}.mp3' for x in ('s53-lun-sesenta', 's53-mar-sucursales', 's53-mie-minutos', 's53-vie-sueldo', 's44-lun-tarde', 's44-mie-inspeccion', 's45-dlg-02', 's53b-jue-uvas')]; fu = [f for f in fu if f.exists()]
mur = np.zeros((2, n))
for k in range(14):
    r = [.86, .93, 1., 1.08, 1.17][k % 5]; x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(fu[k % len(fu)]), '-ac', '1', '-ar', str(int(SR / r)), '-f', 's16le', '-']), np.int16).astype(float)[::-1] / 32768
    x = np.tile(x, 1 + (n + 3 * SR) // len(x))[int(rng.random() * 2.9 * SR):][:n]; p = rng.random() * 1.6 - .8; mur += x * np.array([[1 - p * .6], [1 + p * .6]]) * (.6 + .4 * np.sin(np.arange(n) / SR * (.3 + rng.random() * .5) + rng.random() * 6))
mur = np.stack([banda(c, 160, 850) for c in mur]); mur /= np.sqrt((mur ** 2).mean())
for k in range(15): # copas y cubiertos lejanos
    t = rng.random() * (D - 5); pon(sala, toque(2300 + rng.random() * 1700, .5, 4), t, .016 + .012 * rng.random(), rng.random() * 1.6 - .8)
env = np.interp(np.arange(n) / SR, [0, 1, T['camp'][0], T['camp'][3] + 2, T['frases'][8][0], T['frases'][9][1], T['apaga'] - .2, T['apaga'] + .5, D], [.8, 1, .75, .75, .4, .85, .8, .45, .2]); sala += mur * env * .021
t = tt(2.4); ir = np.stack([banda(rng.standard_normal(len(t)), 120, 3200) * np.exp(-t * 3.1) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); N = 2 ** int(np.ceil(np.log2(n + len(t))))
conv = lambda x, h: np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N), N)[:n]
eco = np.stack([conv(sala[i] + .35 * seco[i], ir[i]) for i in range(2)]); aire = banda(rng.standard_normal(n), 60, 500) * .004
w = wave.open(str(sal / 'voz.wav')); v = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = v / np.sqrt((v[np.abs(v) > .02] ** 2).mean()) * .17
k = np.ones(int(.12 * SR)) / int(.12 * SR); hay = np.minimum(1, np.convolve(np.abs(v), k, 'same') / .04); baja = 1 - .45 * hay
o = (sala * .75 + seco * .85 + eco * .5 + aire) * baja + v + np.stack([conv(v, ir[i]) for i in range(2)]) * .05
fin = np.interp(np.arange(n) / SR, [0, D - .7, D], [1, 1, 0]); o = np.tanh(o * fin * 1.1); print('pico', np.abs(o).max(), 'fondo/voz', round(20 * np.log10(np.sqrt(((o - v) ** 2).mean()) / .17), 1))
with wave.open(str(sal / 'mezcla.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1).T * 32000).astype(np.int16).tobytes())
