"""Sonido propio de "Gerentes": oficina quieta, teclado de teléfono, avisos de madera y vibración sobre la mesa. python sonido.py info.json salida.wav"""
import json, subprocess, sys, wave, numpy as np
I = json.load(open(sys.argv[1])); SR = 44100; D = I['dur']; n = int(SR * D); g = np.random.default_rng(53); L = np.zeros((n, 2)); T = lambda d: np.arange(int(d * SR)) / SR
def fil(x, a, b):  # pasa banda por FFT
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * (1 / (1 + (a / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / b) ** 4)), len(x))
def pon(b, t, v, p=0.):
    a = int(t * SR); m = min(len(b), n - a)
    if m > 0: L[a:a + m, 0] += b[:m] * v * (1 - p) ** .5; L[a:a + m, 1] += b[:m] * v * (1 + p) ** .5
ru = lambda d: g.standard_normal(int(d * SR)); s = lambda f, t: np.sin(2 * np.pi * f * t)
def tecla(f, d=.05): t = T(d); return fil(ru(d), 900, 5200) * np.exp(-t * 170) * 1.6 + s(f, t) * np.exp(-t * 95) * .8
def madera(f, d=.42): t = T(d); return (s(f, t) + .35 * s(f * 3.93, t) * np.exp(-t * 34) + .12 * s(f * 9.2, t) * np.exp(-t * 80)) * np.exp(-t * 11) * np.minimum(1, t * 900)
def vibra(d):  # motor + mesa que traquetea
    t = T(d); e = np.minimum(1, t * 45) * np.minimum(1, (d - t) * 28); m = np.sign(s(158, t)) * .35 + s(158, t) + .5 * s(316, t); return fil(m * (1 + .35 * s(23, t)) + fil(ru(d), 500, 2600) * (s(158, t) > .5) * 1.2, 90, 2600) * e
for e in I['sfx']:
    t, k = e['t'], e['k']; r = g.random()
    if k == 'tecla': pon(tecla(520 + 130 * r), t, .34 + .1 * r, .3 * r - .15)
    if k == 'espacio': pon(tecla(300, .07), t, .42)
    if k == 'borra': pon(tecla(240, .07), t, .46, .2)
    if k == 'aviso': pon(madera(587), t, .42, -.25); pon(madera(880), t + .085, .4, -.2)
    if k == 'aviso2': pon(madera(494), t, .42, .3); pon(madera(659), t + .085, .34, .3)
    if k == 'envio': x = T(.11); pon(np.sin(2 * np.pi * np.cumsum(np.geomspace(330, 760, len(x))) / SR) * np.sin(np.pi * x / .11) ** 2, t, .4); pon(fil(ru(.11), 1500, 6000) * np.exp(-x * 40), t, .25)
    if k == 'vibra': pon(vibra(.17), t, .3); pon(vibra(.23), t + .27, .3)
    if k == 'toque': pon(tecla(190, .08), t, .5)
    if k == 'abre': x = T(.3); pon(fil(ru(.3), 500, 3800) * np.sin(np.pi * x / .3) ** 2, t, .4)
    if k == 'nombre': pon(madera(294, .9), t, .55); pon(madera(440, .9), t + .13, .45); pon(madera(587, 1.1), t + .26, .45)
    if k == 'mesa': x = T(.25); pon(s(92, x) * np.exp(-x * 26) * 1.3 + fil(ru(.25), 200, 1800) * np.exp(-x * 60), t + .2, .7)
# oficina: aire, zumbido de lámpara y reloj de pared, que sube en la pausa
t = np.arange(n) / SR; a, b = I['pausa']; sub = np.interp(t, [a, a + 1.2, b - .05, b], [0, 1, 1, 0]) + np.interp(t, [I['final'] + 1.2, I['final'] + 2], [0, .5])
for c in (0, 1): L[:, c] += fil(g.standard_normal(n), 80, 520) * .05 * (1 - .35 * np.clip(sub, 0, 1)) + (s(120, t) + .4 * s(240, t)) * .004
for i in range(int(D / .5)):
    x = i * .5 + .2; v = .05 + .3 * float(np.interp(x, t[::400], sub[::400])); pon(fil(ru(.07), 1500, 4200) * np.exp(-T(.07) * 95) + s(1150 if i % 2 else 930, T(.07)) * np.exp(-T(.07) * 110) * .6, x, v, .4)
f = int(.5 * SR); L[-f:] *= np.linspace(1, 0, f)[:, None]; L /= abs(L).max() * 1.02
raw = sys.argv[2] + '.raw.wav'
with wave.open(raw, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((L * 32000).astype('<i2').tobytes())
def mide(x): 
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', x, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]; return float(e.split('I:')[1].split()[0])
G = -14.5 - mide(raw)
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={G}dB,aresample=176400,alimiter=limit=0.8:attack=1:release=60:level=0,aresample=44100', sys.argv[2]], check=True); G += (-14.4 - mide(sys.argv[2])) * 1.2
print('LUFS', mide(sys.argv[2]), 'ganancia', round(G, 1))
