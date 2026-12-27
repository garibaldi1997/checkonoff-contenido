"""Música original + efectos sincronizados con la imagen: python sonido.py info.json bed.wav"""
import json, sys, wave, numpy as np
I = json.load(open(sys.argv[1])); SR = 44100; n = int(SR * (I['dur'] + .2)); rng = np.random.default_rng(7); out = np.zeros(n)
def pon(b, t, v):
    a = int(t * SR)
    if 0 <= a < n: m = min(len(b), n - a); out[a:a + m] += b[:m] * v
T = lambda d: np.arange(int(d * SR)) / SR
sen = lambda f, t: np.sin(2 * np.pi * f * t)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def barrido(a, b, t): return np.sin(2 * np.pi * np.cumsum(np.geomspace(a, b, len(t))) / SR)
def efecto(k):
    if k == 'pop': t = T(.09); return barrido(420, 900, t) * np.exp(-t * 45)
    if k == 'bloque': t = T(.12); return (barrido(260, 130, t) * .9 + lp(rng.standard_normal(len(t)), 6) * .5 * np.exp(-t * 120)) * np.exp(-t * 32)
    if k == 'golpe': t = T(.45); return barrido(150, 42, t) * np.exp(-t * 9) * 1.5 + lp(rng.standard_normal(len(t)), 9) * np.exp(-t * 60)
    if k == 'fuera': t = T(.36); return lp(rng.standard_normal(len(t)), 14) * np.sin(np.pi * t / .36) ** 2 * 1.6
    if k == 'moneda': t = T(.3); return (sen(2350, t) + .6 * sen(3520, t)) * np.exp(-t * 17) * .5
    if k == 'alerta': t = T(.14); return np.sign(sen(620, t)) * np.exp(-t * 18) * .35
    if k == 'ding': t = T(.5); return (sen(1318, t) + .5 * sen(1976, t)) * np.exp(-t * 9) * .55
# base: 112 bpm, bajo + acorde corto + bombo y palmada
B = 60 / 112; ac = [[57, 64, 69, 72], [53, 60, 65, 69], [48, 55, 60, 64], [55, 62, 67, 71]]; hz = lambda m: 440 * 2 ** ((m - 69) / 12); mus = np.zeros(n)
def mm(b, t, v):
    a = int(t * SR)
    if a < n: m = min(len(b), n - a); mus[a:a + m] += b[:m] * v
for k in range(int(I['dur'] / B) + 1):
    t0 = k * B; c = ac[(k // 4) % 4]; t = T(.2); mm(barrido(120, 45, t) * np.exp(-t * 16), t0, .55 if k % 2 == 0 else .25)
    if k % 2: t = T(.1); mm(lp(rng.standard_normal(len(t)), 3) * np.exp(-t * 42), t0, .22)
    t = T(.05); mm(rng.standard_normal(len(t)) * np.exp(-t * 120), t0 + B / 2, .05)
    t = T(B * .8); mm(sen(hz(c[0] - 12), t) * np.exp(-t * 4) + .3 * sen(hz(c[0]), t) * np.exp(-t * 6), t0 + (B / 2 if k % 4 == 3 else 0), .3)
    for d in (0, B * .75):
        t = T(.22); mm(sum(sen(hz(m), t) + .3 * sen(hz(m) * 2, t) for m in c[1:]) * np.exp(-t * 14), t0 + d, .05)
for e in I['sfx']: pon(efecto(e['tipo']), e['t'], .42 * e['v'])
o = mus * .55 + out; o = np.tanh(o * .9); 
with wave.open(sys.argv[2], 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 30000).astype(np.int16).tobytes())
