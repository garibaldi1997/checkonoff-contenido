"""Voz, cajita de musica original (8 notas), noche y efectos. python sonido.py <trabajo>  -> tiempos.json + mezcla.wav"""
import json, pathlib, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
AQ = pathlib.Path(__file__).resolve().parent; VZ = AQ.parents[2] / 'voz'; T = pathlib.Path(sys.argv[1]); SR = 48000; r = np.random.default_rng(6)
# toma, texto en pantalla, espera despues, (pausa interna maxima), medios tonos
G = [('01c', 'Queridos Reyes Magos… soy la de… nómina.', .25, .3, 0), ('02', 'Este año me porté bien, ¿eh? Cuadré veinticuatro quincenas.', .55, .42, 0), ('03', 'Y en las veinticuatro, alguien me dijo:', .34, .3, 0), ('04', '“Ahorita te mando las faltas.”', 1.15, .3, .7),
     ('05', 'Así que no quiero oro. Tampoco incienso.', .38, .50, 0), ('06', 'Y la mirra… la verdad, nunca he sabido qué es.', .55, .32, 0), ('07c', 'Lo que quiero es que las faltas me lleguen el día que pasan.', .42, .3, 0), ('08', 'No el día que pago.', .60, .3, 0),
     ('09', 'Y que nadie me escriba el quince, a las seis de la tarde:', .30, .3, 0), ('10', '“Oye… se me pasó uno.”', .85, .3, .7), ('11', 'Ustedes me entienden, ¿no? Trabajan de noche…', .34, .46, 0), ('12', 'y nadie les apunta las horas extra.', 2.40, .3, 0), ('13', 'Ah, y posdata:', .28, .3, 0), ('14', '¿Ustedes a qué hora checan?', .75, .3, 0)]
def lee(n, st):
    f = ['-af', f'rubberband=pitch={2 ** ((st - .25) / 12):.5f}:formant=preserved']
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(VZ / f's01-mar-{n}.mp3'), *f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if p.returncode or not p.stdout: raise SystemExit(p.stderr.decode())
    return np.frombuffer(p.stdout, np.float32).copy()
def limpia(a, W, mx):  # quita silencios de los extremos y acorta los de adentro; los tiempos por palabra se recorren igual
    h = 480; e = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1)); on = np.where(e > .006)[0]; i0, i1 = max(on[0] - 3, 0), on[-1] + 5; keep = np.zeros(len(e) + 9, bool); keep[i0:i1 + 1] = True; k = i0
    while k <= i1:
        if e[min(k, len(e) - 1)] < .006:
            j = k
            while j <= i1 and e[min(j, len(e) - 1)] < .006: j += 1
            n = int(mx * SR / h)
            if j - k > n: keep[k + n // 2: j - (n - n // 2)] = False
            k = j
        else: k += 1
    o = []; 
    for q in np.split(np.arange(len(keep)), np.where(np.diff(keep.astype(int)) != 0)[0] + 1):
        if keep[q[0]]:
            s = a[q[0] * h:(q[-1] + 1) * h].copy(); f = min(240, len(s) // 2)
            if f: s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); o.append(s)
    c = np.r_[0, np.cumsum(keep)] * h / SR; m = lambda t: float(np.interp(t * SR / h, np.arange(len(c)), c)); return np.concatenate(o), [dict(t=m(w['t']), f=m(w['t'] + w['d'])) for w in W]
t = .22; F = {}; piezas = []
for n, tx, g, mx, st in G:
    a, W = limpia(lee(n, st), json.load(open(VZ / f's01-mar-{n}.json')), mx); pal = tx.split(); assert len(pal) == len(W), (n, len(pal), len(W)); d = len(a) / SR
    F[n[:2]] = dict(t=t, f=t + d, tx=tx, w=[[p, t + w['t'], t + w['f']] for p, w in zip(pal, W)]); piezas.append((t, a / np.sqrt((a[np.abs(a) > .02] ** 2).mean()) * .12)); t += d + g; t = 3.07000 if n == '01c' else t
w = lambda n, i: F[n]['w'][i][1]
E = dict(c1=F['02']['t'] - .16, m2=F['03']['t'] - .26, f=F['04']['t'] - .06, c2=F['05']['t'] - .18, c3=F['07']['t'] - .22, c4=F['09']['t'] - .22, w=F['11']['t'] - .62, cam=F['12']['f'] + .16, carta=F['13']['t'] - .16, alba=F['14']['f'] + .55)
E['c'] = E['alba'] + 1.30; E['fin'] = E['c'] + 3.75; E['para'] = F['12']['t'] - .55; E['bebe'] = E['cam'] + .80; E['imp'] = E['c'] + .22; N = int(E['fin'] * SR); L = np.zeros((N, 2), np.float32)
def pon(t, a, g=1., pan=0.): i = max(int(t * SR), 0); a = a[:max(N - i, 0)]; L[i:i + len(a), 0] += a * g * np.sqrt(.5 * (1 - pan)) * 1.414; L[i:i + len(a), 1] += a * g * np.sqrt(.5 * (1 + pan)) * 1.414
bp = lambda a, lo, hi, o=2: sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), a); lp = lambda a, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), a); hp = lambda a, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), a)
ru = lambda d: r.normal(size=int(d * SR)); ti = lambda d: np.arange(int(d * SR)) / SR
def sala(d, lo, hi): x = ru(d) * np.exp(-ti(d) * 6.9 / d); return bp(x, lo, hi) / np.sqrt((x ** 2).sum()) 
# ---- voz: cerca del microfono, cuarto chico con cosas (casi seca)
V = np.zeros(N, np.float32)
for t0, a in piezas: i = int(t0 * SR); a = a[:N - i]; V[i:i + len(a)] += a
V = hp(V, 75); V = V + .42 * bp(V, 120, 260, 1) + .10 * hp(V, 7500) - .16 * bp(V, 2600, 4200, 1); en = np.sqrt(lp(V ** 2, 9, 1).clip(1e-9)); V = V * (np.maximum(en, .05) / .12) ** -.34; V = V + fftconvolve(V, sala(.16, 250, 5200))[:N] * .10
# ---- cajita de musica: 8 notas propias, en 3/4, que se va quedando sin cuerda
def lamina(f, v=1.): t = ti(2.4); q = sum(a * np.sin(2 * np.pi * f * k * t + p) * np.exp(-t * d) for k, a, d, p in ((1, 1, 2.6, 0), (2.004, .22, 4.5, 1), (4.07, .16, 11, 2), (6.31, .10, 24, .5), (9.8, .05, 60, 0))); q[:int(.02 * SR)] += bp(ru(.02), 2500, 9000) * .06 * np.linspace(1, 0, int(.02 * SR)); q[:48] *= np.linspace(0, 1, 48); return q * v
nota = lambda m: 440 * 2 ** ((m - 69) / 12); MOT = [76, 83, 80, 85, 78, 81, 87, 80]; BAJ = [52, 57, 54, 59]
mus = np.zeros((N, 2), np.float32); dr = sala(1.3, 400, 7000)
def toca(t, m, v, pan): i = int(t * SR); a = lamina(nota(m), v)[:max(N - i, 0)]; mus[i:i + len(a), 0] += a * (1 - pan * .4); mus[i:i + len(a), 1] += a * (1 + pan * .4)
tt, k, paso = .0, 0, .40
while tt < E['cam'] - .1:
    fr = max(0, (tt - (E['cam'] - 4.2)) / 4.2); q = paso * (1 + 1.1 * fr ** 2); hum = r.normal() * .008
    if k % 32 < 24 or k % 2 == 0:
        toca(max(tt + hum, 0), MOT[(k + (3 if k % 32 > 15 else 0)) % 8] - (12 if k % 16 > 11 else 0), .055 * r.uniform(.75, 1.05), .5 * np.sin(k * 1.7))
    if k % 4 == 0: toca(max(tt + hum + .01, 0), BAJ[k // 4 % 4] + 12, .035, -.3)
    tt += q; k += 1
for j, m in enumerate((76, 83, 80, 85)): toca(E['alba'] + .15 + j * .34, m, .06, .3 - .2 * j)
for j, m in enumerate((78, 81, 87, 80, 88)): toca(E['imp'] + 1.42 + j * .30, m, .055, -.3 + .15 * j)
mus = np.stack([mus[:, c] * .8 + fftconvolve(mus[:, c], dr)[:N] * .55 for c in (0, 1)], 1)
# ---- ambiente
x = np.arange(N) / SR; env = lambda pts: np.interp(x, *zip(*pts)); noche = env([(0, .12), (E['m2'], .15), (E['f'], .8), (E['w'], .8), (E['w'] + .3, 1.2), (E['alba'] - .1, 1.), (E['alba'] + .5, 0), (E['fin'], 0)])
for f, ra, pa, fa in ((4350, 1.55, -.6, 0), (4780, 1.27, .7, .4), (3920, .93, .1, .7)):
    ph = (x * ra + fa) % 1; g = (ph < .34) * np.sin(np.pi * np.clip(ph / .34, 0, 1)) ** .5 * (np.sin(2 * np.pi * 29 * x) > -.1) * .5; g = lp(g, 300, 1); c = np.sin(2 * np.pi * f * x + .6 * np.sin(2 * np.pi * 57 * x)) * g * noche * .019; L[:, 0] += c * (1 - pa * .7); L[:, 1] += c * (1 + pa * .7)
for c in (0, 1): L[:, c] += lp(hp(ru(E['fin'] + .1)[:N], 90), 420) * .0045 + bp(ru(E['fin'] + .1)[:N], 300, 1800) * .0014 * (1 + .5 * np.sin(x * .8 + c))
# ---- efectos
def papel(d, br=1.): t = ti(d); g = np.interp(t, np.linspace(0, d, 16), r.uniform(.15, 1, 16)) * np.sin(np.pi * t / d) ** .6; return bp(ru(d), 1400, 8500 * br) * g
def golpe(f, d, n=.4): t = ti(d); return (np.sin(2 * np.pi * f * t * (1 + .4 * np.exp(-t * 60))) + n * bp(ru(d), 200, 1600)) * np.exp(-t * 28 / d * .3) * np.minimum(t * 700, 1)
def cera(d, v=1.): t = ti(d); return bp(ru(d), 900, 5200) * (.35 + .65 * np.abs(np.sin(2 * np.pi * r.uniform(5, 7.5) * t + r.uniform(0, 3)))) * np.minimum(1, np.minimum(t, d - t) * 40) * v
pon(.10, papel(.42), .16); pon(.52, golpe(120, .16), .20)  # la carta cae en la bota
for j in range(24): pon(E['c1'] + .30 + j * (F['02']['f'] - E['c1'] - .35) / 24, cera(.075), .085, -.4 + .8 * (j % 6) / 5)
def vibra(d=.42): t = ti(d); return (np.sign(np.sin(2 * np.pi * 172 * t)) * .5 + np.sin(2 * np.pi * 172 * t)) * np.minimum(1, np.minimum(t * 60, (d - t) * 40)) * (.8 + .2 * np.sin(2 * np.pi * 31 * t))
zum = [F['04']['t'] - .34, F['04']['f'] + .06]
for z in zum: pon(z, lp(vibra(), 900), .055); pon(z, lamina(988, 1.), .028)
E['zum'] = zum; c2 = [w('05', 3), w('05', 6), w('06', 2)]; E['raya'] = [w('05', 3) + .55, w('05', 6) + .62]
for q in (E['c2'] + .1, w('05', 5) - .12, w('06', 0) - .1): pon(q, cera(.5), .10)
for q in E['raya']: pon(q, cera(.16), .17); pon(q + .19, cera(.15), .17)
pon(w('06', 5), cera(.32), .13)
E['cae'] = w('07', 9); pon(E['c3'] + .12, cera(.6), .09); pon(E['cae'], golpe(210, .12), .24); pon(E['cae'], lamina(nota(88), 1.), .05); pon(w('08', 0), cera(.35), .11); pon(w('08', 3) + .1, cera(.2), .15); pon(w('08', 3) + .33, cera(.18), .15)
E['seis'] = w('09', 9) + .1
for j in range(10): pon(E['c4'] + .25 + j * (E['seis'] - E['c4'] - .25) / 10, golpe(1500, .03, 1.), .10)
pon(E['seis'], lamina(nota(76), 1.), .06); pon(E['seis'] + .02, golpe(300, .1), .14); pon(F['10']['t'] - .12, golpe(500, .07, .1), .16); pon(F['10']['t'] - .05, lp(vibra(.3), 900), .045)
pas = [E['para'] + .10, E['para'] + .32, E['para'] + .54]; E['pasos'] = pas  # tres pisadas: cada Rey se planta
for j, q in enumerate(pas): pon(q, golpe(78 + 9 * j, .30, .5), .34, .5 - .5 * j); pon(q + .02, papel(.25, .4), .05, .5 - .5 * j)
for q in np.arange(E['w'] + .1, E['para'] - .1, .47): pon(q, golpe(70, .22, .4), .11, r.uniform(-.6, .4))
# sorbo de camello: burbujeo humedo que sube
for j in range(7):
    d = .12; t_ = ti(d); f0 = 330 + 45 * j + r.uniform(-30, 30); s_ = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.1 * t_ / d)) / SR) * np.sin(np.pi * t_ / d) ** 2 + bp(ru(d), 700, 3200) * .55 * np.sin(np.pi * t_ / d); pon(E['bebe'] + .30 + j * .135 + r.uniform(-.01, .01), s_, .30, -.3)
q = ti(.34); pon(E['bebe'] + 1.42, bp(ru(.34), 180, 1100) * np.sin(np.pi * q / .34) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 27 * q)), .42, -.3)  # resoplido
for a_, b_ in (('13', 0), ('14', 0)): d = F[a_]['f'] - F[a_]['t']; s_ = bp(ru(d), 2200, 7000) * (np.sin(2 * np.pi * 6.3 * ti(d)) > -.3) * .5; pon(F[a_]['t'], lp(s_, 6500), .035, .2)
for j, (q, f) in enumerate(((.12, 3100), (.40, 3500), (.66, 2900), (1.15, 3300), (1.9, 3600), (2.2, 3150), (3.2, 3400), (3.45, 3000), (4.3, 3500))):  # pajaritos
    t_ = ti(.13); pon(E['alba'] + q, np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(2 * np.pi * 9 * t_ + j)) / SR) * np.sin(np.pi * t_ / .13) ** 2, .028, .7 - .3 * (j % 4))
im = ti(1.15); pon(E['imp'], (bp(ru(1.15), 1500, 6000) * .5 + .4 * np.sign(np.sin(2 * np.pi * 96 * im)) * bp(ru(1.15), 600, 3000)) * (np.sin(2 * np.pi * 11 * im) > -.35) * np.minimum(1, np.minimum(im * 50, (1.15 - im) * 50)), .085)
E['sellos'] = [E['imp'] + .28 + .27 * j for j in range(3)]
for j, q in enumerate(E['sellos']): pon(q, lamina(1568 * [1, 1.122, 1.335][j], 1.), .05)
# ---- mezcla: la musica se agacha con la voz
duck = 1 - .52 * np.clip(lp((np.abs(V) > .015).astype(float), 3, 1) * 1.6, 0, 1); fv = env([(0, 1), (E['fin'] - .5, 1), (E['fin'], 0)]); M = V[:, None] * 1.0 + (L * 1.35 + mus * 2.1) * duck[:, None]; M = M * fv[:, None]; M = np.tanh(M * 1.5) / 1.5
import wave
def sv(n, a): a = np.clip(a, -1, 1); f = wave.open(str(T / n), 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32767).astype('<i2').tobytes()); f.close()
sv('crudo.wav', M / np.abs(M).max() * .8)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(T / 'crudo.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(m[m.rindex('{'):]); gan = -14 - float(j['input_i'])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(T / 'crudo.wav'), '-af', f'volume={gan:.2f}dB,alimiter=limit=.80:attack=3:release=60:level=0', '-ar', '48000', str(T / 'mezcla.wav')], check=True)
json.dump(dict(ev=E, fr=F), open(T / 'tiempos.json', 'w'), ensure_ascii=False, indent=1, default=float); print({k: (round(v, 2) if not isinstance(v, list) else [round(x, 2) for x in v]) for k, v in E.items()}, 'ganancia', round(gan, 1))
