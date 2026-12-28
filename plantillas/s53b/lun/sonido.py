"""Llamada a dos voces: arma el ritmo de la platica, el ambiente y los efectos. python sonido.py <salida>
Sale <salida>/mezcla.wav y <salida>/tiempos.json (frases, palabras, envolvente de cada voz, eventos)."""
import json, subprocess, sys, wave, pathlib, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
R = pathlib.Path(__file__).resolve().parents[3]; SR = 44100; rng = np.random.default_rng(28); out = pathlib.Path(sys.argv[1])
# (id, archivo, palabra ini, palabra fin, espera desde que acabo lo anterior [negativa = se enciman], ganancia)
G = [('j1a', 'j01', 0, 3, .12, 1), ('j1b', 'j01', 3, 7, .16, 1), ('d1', 'd02', 0, 4, .30, 1),
     ('j2a', 'j03', 0, 2, .20, .85), ('j2b', 'j03', 2, 3, .16, .95), ('d2a', 'd04', 0, 2, .46, 1), ('d2b', 'd04', 2, 7, .14, 1), ('d2c', 'd04', 7, 13, .24, 1),
     ('j3a', 'j05', 0, 3, -.13, .95), ('j3b', 'j05', 3, 5, .03, .9), ('d3a', 'd06', 0, 1, -.16, .85), ('d3b', 'd06', 1, 5, .30, 1), ('d3c', 'd06', 5, 12, .10, 1),
     ('j4', 'j07', 0, 1, .10, 1), ('d4a', 'd08', 0, 1, .52, .8), ('d4b', 'd08', 1, 6, .34, .95),
     ('j5', 'j09', 0, 1, 1.95, .8), ('d5', 'd10', 0, 2, .52, .9), ('j6', 'j11', 0, 4, .8, .9),
     ('d6a', 'd12', 0, 4, .26, 1), ('d6b', 'd12', 4, 11, .22, 1), ('d6c', 'd13', 0, 4, .42, 1), ('j7', 'j14', 0, 2, -.06, 1), ('d7', 'd15', 0, 3, .24, .95),
     ('j8a', 'j16', 0, 1, .6, 1), ('j8b', 'j16', 1, 5, .20, 1), ('d8', 'd17', 0, 4, -.05, 1), ('j9', 'j18b', 0, 2, .34, 1)]
RAP = dict(d04=1.05, d06=1.05, d12=1.07)  # ella ya trae los numeros en la cabeza
def f(x, a, b=None, o=3): return sosfilt(butter(o, a if b is None else [a, b], 'high' if b is None else 'band', fs=SR, output='sos'), x)
def lp(x, a, o=3): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
def lee(n, tono):
    c = ['ffmpeg', '-v', 'error', '-i', str(R / f'voz/s53b-lun-{n}.mp3'), '-ac', '1', '-ar', str(SR)]
    if n in RAP: c += ['-af', f'atempo={RAP[n]}']
    if tono != 1: c += ['-af', f'aresample={SR},asetrate={int(SR * tono)},aresample={SR},atempo={1 / tono:.4f}']
    k = RAP.get(n, 1); a = np.frombuffer(subprocess.check_output(c + ['-f', 'f32le', '-']), np.float32).astype(float); return a, [{**w, 't': w['t'] / k, 'd': w['d'] / k} for w in json.load(open(R / f'voz/s53b-lun-{n}.json'))]
def env(a, w=220): return np.sqrt(np.convolve(a * a, np.ones(w) / w, 'same'))
def corte(a, W, i0, i1):
    """recorta exacto: busca el silencio alrededor de las palabras pedidas"""
    e = env(a); vivo = e > .009; ti = W[i0]['t'] + .07; tf = W[i1 - 1]['t'] + W[i1 - 1]['d'] + .08
    p, q = int(ti * SR), min(int(tf * SR), len(a) - 1); lim0 = 0 if i0 == 0 else int((W[i0 - 1]['t'] + W[i0 - 1]['d'] * .6 + .08) * SR); lim1 = len(a) - 1 if i1 >= len(W) else int((W[i1]['t'] + .16) * SR)
    v = np.where(vivo[lim0:lim1])[0] + lim0; m = np.where(np.diff(v) > .07 * SR)[0]; bl = np.split(v, m + 1)  # bloques con voz
    c = (p + q) / 2; el = [b for b in bl if b[-1] > p - .02 * SR and b[0] < q + .02 * SR and min(b[-1], q) - max(b[0], p) > .35 * min(len(b), q - p)] or [v]
    x0, x1 = max(el[0][0] - int(.012 * SR), lim0), min(el[-1][-1] + int(.05 * SR), len(a))
    s = a[x0:x1].copy(); n = int(.010 * SR); s[:n] *= np.linspace(0, 1, n); n = int(.035 * SR); s[-n:] *= np.linspace(1, 0, n); return s, x0 / SR
T, fr = 0, []
for i, (k, ar, a0, a1, esp, g) in enumerate(G):
    a, W = lee(ar, .955 if ar[0] == 'j' else 1.0); s, x0 = corte(a, W, a0, a1); T0 = T + esp
    fr.append(dict(id=k, q=k[0], t=T0, d=len(s) / SR, s=s, g=g, w=[dict(w=w['w'], t=round(max(0, w['t'] + .07 - x0) + T0, 3)) for w in W[a0:a1]])); T = T0 + len(s) / SR
F = {x['id']: x for x in fr}; COLGAR = T + .42; DUR = round(COLGAR + 4.2, 2); N = int(DUR * SR)
pistas = {'j': np.zeros(N), 'd': np.zeros(N)}
for x in fr: i = int(x['t'] * SR); s = x['s'] / (np.sqrt((x['s'] ** 2).mean()) + 1e-6) * .11 * x['g']; pistas[x['q']][i:i + len(s)] += s
def soplo(t, d, amp, a, b, p):  # respiracion por la bocina
    n = int(d * SR); u = np.linspace(0, 1, n); s = f(rng.standard_normal(n), a, b, 2) * np.sin(np.pi * u ** .6) ** 1.6 * amp; i = int(t * SR); pistas[p][i:i + n] += s
soplo(F['j5']['t'] - .46, .38, .022, 500, 2200, 'j'); soplo(F['j6']['t'] - .52, .4, .03, 400, 2400, 'j'); soplo(F['d2a']['t'] - .3, .24, .010, 900, 5200, 'd'); soplo(F['d3b']['t'] - .24, .2, .008, 900, 5200, 'd'); soplo(F['d6a']['t'] - .22, .2, .009, 900, 5200, 'd'); soplo(F['j8a']['t'] - .5, .36, .02, 400, 2200, 'j')
# el por telefono: banda angosta, compresion y un poco de rasposo
j = f(pistas['j'], 300, 3700, 3); j = np.tanh(j * 9) / 6.2; j += f(j, 900, 1900, 1) * .5; j = lp(j, 4000, 3)
linea = f(rng.standard_normal(N), 380, 3000, 2) * .0030; linea += np.sin(2 * np.pi * 60 * np.arange(N) / SR) * .0008
ab = np.where(np.arange(N) / SR < COLGAR, 1.0, 0.0); j = (j + linea) * ab
# ella en el cuarto: cuerpo cercano y una cola corta
ir = rng.standard_normal(int(.32 * SR)) * np.exp(-np.arange(int(.32 * SR)) / SR / .06); ir = lp(ir, 4200); ir[:int(.006 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
d = f(pistas['d'], 95); d = np.tanh(d * 2.2) / 2.0; d = d + fftconvolve(d, ir)[:N] * .13
fx = np.zeros(N); ev = {}
def pon(t, s, g=1): i = int(t * SR); m = min(len(s), N - i); fx[i:i + m] += s[:m] * g if m > 0 else 0
def clic(fr_, d_, a=1): n = int(.09 * SR); u = np.arange(n) / SR; return (np.sin(2 * np.pi * fr_ * u) * np.exp(-u / d_) + f(rng.standard_normal(n), 1500, 7000, 2) * np.exp(-u / (d_ * .35)) * .8) * a
def pluma(t, d_, trazos, g=1):  # rasguño de la pluma, un pulso por trazo
    n = int(d_ * SR); u = np.linspace(0, 1, n); e = np.abs(np.sin(np.pi * trazos * u + .35 * np.sin(9 * u))) ** .55 * (.75 + .25 * np.sin(2 * np.pi * 37 * u * d_)); e *= np.clip(np.minimum(u, 1 - u) * 30, 0, 1)
    s = f(rng.standard_normal(n), 1700, 6200, 2) * e * .026 + lp(rng.standard_normal(n), 240) * e * .03; pon(t, s, g)
def ini(k, i=0): return F[k]['w'][i]['t']
E = dict(treinta=ini('d2a', 1), c48=ini('d2c', 0) + .35, tacha=ini('d3c', 2), c46=ini('d3c', 4), dos=ini('d4b', 1), cuenta=F['d4b']['t'] + F['d4b']['d'] - .2, corteP=F['d4b']['t'] + F['d4b']['d'] + .8, corteB=F['d6a']['t'] - .30, por=ini('d6b', 4), igual=ini('d6c', 1), sem=ini('d7', 2), corteA2=F['j8a']['t'] - .32, lunes=ini('d8', 2), colgar=COLGAR, fin=COLGAR + .62, dur=DUR)
for k, d_, n in (('treinta', .62, 8), ('c48', .4, 4), ('tacha', .2, 1), ('c46', .5, 5), ('dos', .36, 2), ('cuenta', .8, 7), ('igual', .8, 7), ('sem', .55, 6), ('lunes', .7, 7)): pluma(E[k], d_, n)
E['teclas'] = [E['corteB'] + .28 + x for x in (0, .19, .33, .6)] + [E['por'] - .62, E['por'] - .42, E['por'] - .26, E['por'] + .15]; E['teclas'] += [E['igual'] - .28]
for i, t in enumerate(E['teclas']): pon(t, clic(210 + 25 * (i % 3), .012), .055 if i < 8 else .085)
# silla que cruje en el silencio; luego nada: solo la linea
n = int(.34 * SR); u = np.arange(n) / SR; pon(E['corteP'] + .12, f(np.sign(np.sin(2 * np.pi * np.cumsum(38 + 26 * np.sin(5 * u)) / SR)) * np.sin(np.pi * u / .34) ** 2, 250, 1500, 2), .010)
# cuelga: clic en la linea, plastico sobre la base, resorte del gancho
pon(COLGAR - .02, f(clic(900, .006), 320, 3300), .10); n = int(.25 * SR); u = np.arange(n) / SR
pon(COLGAR + .46, np.sin(2 * np.pi * 128 * u) * np.exp(-u / .03) + f(rng.standard_normal(n), 500, 2600, 2) * np.exp(-u / .014), .19); pon(COLGAR + .535, clic(310, .016), .12)
cu = np.zeros(N); base = lp(rng.standard_normal(N), 420, 2); tt = np.arange(N) / SR; vent = base * .010 * (1 + .18 * np.sin(2 * np.pi * .31 * tt)) + f(rng.standard_normal(N), 600, 2600, 1) * .0011 + np.sin(2 * np.pi * 118 * tt) * .0009
for t in np.arange(.5, DUR, 1.0): i = int(t * SR); s = clic(1900, .004); m = min(len(s), N - i); cu[i:i + m] += s[:m] * .0045  # reloj de pared
cu = fftconvolve(cu, ir)[:N] * .6 + cu
sil = 1 + .55 * np.clip((tt - E['cuenta'] - .9) / .4, 0, 1) * np.clip((F['j5']['t'] + .1 - tt) / .3, 0, 1); amb = (vent + cu) * sil
pan = lambda x, p: np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.414
m = pan(j * 1.0, -.16) + pan(d, .14) + pan(fx, .05) + pan(amb, 0); r_ = np.roll(amb, 911); m[:, 1] += (r_ - amb) * .5
fo = np.clip((DUR - tt) / .5, 0, 1); m *= fo[:, None]
with wave.open(str(out / 'mezcla_c.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m * 1.4, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'mezcla_c.wav'), '-af', 'acompressor=threshold=-20dB:ratio=2:attack=12:release=180,volume=5dB,alimiter=limit=0.8:level=0', str(out / 'mezcla_p.wav')], check=True)
r = subprocess.run(['ffmpeg', '-i', str(out / 'mezcla_p.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(r.rsplit('I:', 1)[1].split()[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'mezcla_p.wav'), '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:level=0', '-ar', '44100', str(out / 'mezcla.wav')], check=True)
q = lambda x: [round(float(v), 3) for v in np.clip(env(x, 900)[::SR // 60] / .16, 0, 1)]
json.dump(dict(frases=[{k: v for k, v in x.items() if k not in ('s', 'g')} for x in fr], ev=E, voz=dict(j=q(pistas['j']), d=q(pistas['d']))), open(out / 'tiempos.json', 'w'), ensure_ascii=False)
for x in fr: print(f"{x['t']:6.2f} {x['d']:.2f} {x['q']} {' '.join(w['w'] for w in x['w'])}")
print({k: v if isinstance(v, list) else round(v, 2) for k, v in E.items()}, 'entrada', I)
