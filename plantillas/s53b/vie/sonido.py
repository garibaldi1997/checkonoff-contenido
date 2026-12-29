"""Sonido propio: plumón que rechina, papel, cinta, cuarto y un radio lejano. python sonido.py <salida.wav> <carpeta voz>"""
import sys, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from guion import *
SR = 44100; n = int(DUR * SR); r = np.random.default_rng(5); mix = np.zeros(n)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def pon(x, t, g=1.):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, n - i)]; mix[i:i + len(x)] += x * g
def env(m, a, d):
    e = np.ones(m); k = min(m // 2, int(a * SR)); j = min(m // 2, int(d * SR)); e[:k] = np.linspace(0, 1, k); e[m - j:] = np.linspace(1, 0, j); return e
def golpe(f, d, ruid=.5, br=1800):
    m = int(d * SR); t = np.arange(m) / SR; return np.sin(2 * np.pi * f * t * (1 - .8 * t)) * np.exp(-t * 34) + ruid * bp(r.normal(size=m), 200, br) * np.exp(-t * 90)
def azar(m, paso, a, b): x = np.arange(0, m + paso, paso); return np.interp(np.arange(m), x, r.uniform(a, b, len(x)))
# plumón: soplido de fieltro + rechinido que sigue la velocidad y la dirección del trazo
for t0, t1, capa, P, rad, col in T:
    if t1 <= 0: continue
    m = int(max(.05, t1 - t0) * SR); u = np.linspace(0, len(P) - 1, m); ix = np.arange(len(P)); L = np.hypot(*np.diff(P, axis=0).T).sum()
    baja = np.interp(u, ix, np.gradient(P[:, 1])) / 1.5; e = env(m, .006, .02)
    pon(bp(r.normal(size=m), 900, 5200) * e * azar(m, 1200, .6, 1), t0, .050 + .012 * rad / 5)
    if L > 40:
        fa = np.cumsum(2 * np.pi * (1750 if col is ROJO else 2150) * (1 + .10 * baja + azar(m, 900, -.04, .04)) / SR); am = np.clip(azar(m, 1400, -.7, 1), 0, 1)
        pon((np.sin(fa) + .45 * np.sin(2.01 * fa) + .2 * np.sin(3.02 * fa)) * am * e, t0, .017 + .02 * min(1, L / 400))
    pon(golpe(170, .05, .9), t0 - .008, .07)
def papel_(d, dens):
    m = int(d * SR); x = np.zeros(m)
    for _ in range(int(dens * d)):
        k = r.integers(60, 900); i = r.integers(0, max(1, m - k)); x[i:i + k] += r.normal(size=k) * np.exp(-np.linspace(0, 6, k)) * r.exponential(.6)
    return bp(x, 700, 9000) * env(m, .02, .06)
pon(papel_(.12, 60), NOTA[0] - .02, .30); pon(golpe(120, .12), NOTA[0] + .14, .30)
pon(papel_(.22, 90), NOTA[1] - .05, .30); pon(papel_(.5, 210), NOTA[1] + .14, .42); pon(golpe(150, .1, .4), NOTA[1] + 1.05, .18)
pon(papel_(.3, 40), ENDEREZA, .22)
for k, tc in enumerate(CINTAS + [CAPTURA]):                      # cinta que se despega a tironcitos y luego el dedo que la pega
    m = int(.24 * SR); t = np.arange(m) / SR; j = np.repeat(r.uniform(.2, 1, m // 110 + 1), 110)[:m]
    pon(bp(r.normal(size=m) * j, 1100, 7000) * env(m, .03, .02) * (.4 + 2.4 * t), tc - .25, .15); pon(golpe(105 + 9 * k, .14, .7), tc + 1 / FPS, .36)
pon(papel_(.14, 70), SELLO - .1, .2); pon(golpe(96, .16, .8, 1400), SELLO + 1 / FPS, .42)      # la calcomanía
# radio lejano: un vals lento de guitarra inventado aquí, por una bocina chiquita
def cuerda(f, d):
    p = int(SR / f); b = np.convolve(r.uniform(-1, 1, p), np.ones(4) / 4, 'same'); m = int(d * SR); o = np.zeros(m)
    for i in range(0, m, p): b = .5 * (b + np.roll(b, 1)) * .996; o[i:i + p] = b[:m - i]
    return o * env(m, .001, .1)
rad = np.zeros(n + SR * 4); q = .47; ac = [(110, 220, 261.6, 329.6), (73.4, 220, 293.7, 349.2), (98, 196, 246.9, 293.7), (130.8, 196, 261.6, 329.6)]
mel = [659.3, 587.3, 523.3, 493.9, 440, 493.9, 523.3, 587.3, 523.3, 440, 392, 440, 493.9]
def toca(f, d, t, g): x = cuerda(f, d); i = int(t * SR + r.normal() * 200 + 900); rad[i:i + len(x)] += x[:len(rad) - i] * g
for c in range(int(DUR / q / 3) + 1):
    A = ac[c % 4]
    for b, fs in enumerate(((A[0],), A[1:], A[1:])):
        for f in fs: toca(f, 1.1, (c * 3 + b) * q, .7 if b == 0 else .34)
    for b in ((0, 1.5) if c % 2 == 0 else (0, 1, 2)): toca(mel[(c * 2 + int(b)) % 13], 1.3, (c * 3 + b) * q, .62)
def cola(d, k, a, b): m = int(d * SR); return bp(r.normal(size=m) * np.exp(-np.linspace(0, k, m)), a, b)
rad = bp(rad[:n], 420, 2600, 3); rv = fftconvolve(rad, cola(.7, 7, 250, 3000))[:n]; rad = rad / rad.std() * .35 + rv / rv.std() * .65
piso = bp(r.normal(size=n), 60, 500); mix += rad * .0125 + piso / piso.std() * .0035
# voz, en ese mismo cuarto
voz = np.zeros(n)
for a, i0, i1, t in VOZ:
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{sys.argv[2]}/s53b-vie-{a}.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']), np.int16)[int(i0 * SR):int(i1 * SR)] / 32768
    x = x * env(len(x), .012, .04); k = int(t * SR); voz[k:k + len(x)] += x[:n - k]
cu = fftconvolve(voz, cola(.18, 8, 300, 4500))[:n]; voz = voz / np.abs(voz).max() * .8; voz = voz + cu / cu.std() * voz.std() * .16
a_ = np.convolve(np.abs(voz), np.ones(4410) / 4410, "same"); mix *= 1 - .55 * np.clip(a_ / .05, 0, 1)      # los ruidos se agachan cuando habla
o = np.tanh((voz * 1.5 + mix * 1.5) * 1.1) / 1.1; k = int(.25 * SR); o[-k:] *= np.linspace(1, 0, k)
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o.clip(-1, 1) * 32767).astype(np.int16).tobytes())
