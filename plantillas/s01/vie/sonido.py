"""Audioguia: voz por bocina chica con eco de sala, pitido, pasos en marmol, murmullo y reflectores. python sonido.py <trabajo> -> tiempos.json + mezcla.wav"""
import json, pathlib, subprocess, sys, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
AQ = pathlib.Path(__file__).resolve().parent; VZ = AQ.parents[2] / 'voz'; T = pathlib.Path(sys.argv[1]); T.mkdir(parents=True, exist_ok=True); SR = 48000; r = np.random.default_rng(3)
ti = lambda d: np.arange(int(d * SR)) / SR; ru = lambda d: r.normal(size=int(d * SR))
bp = lambda a, lo, hi, o=2: sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), a); lp = lambda a, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), a); hp = lambda a, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), a)
# toma, pieza (numero de la audioguia), subtitulo, espera antes
G = [('01', 0, 'Bienvenido al Museo\nde la Asistencia.', .30), ('02', 1, 'Pluma con estambre.', .52), ('03', 1, 'La amarraron para que\nnadie se la llevara.', .24), ('04', 1, 'Se llevaron la libreta.', .42),
     ('05', 2, 'Libreta, recuperada.', .92), ('06b', 2, 'Observe las firmas.', .28), ('06c', 2, 'Son nueve personas…\ny una sola letra.', .24), ('07', 3, 'Recado en servilleta.', .80), ('08', 3, 'Dice: “Llegué a las ocho,\nluego le explico”.', .26), ('09', 3, 'Los expertos\nsiguen esperando.', .48),
     ('10', 4, 'Última vitrina.', 1.25), ('10b', 4, 'Está vacía.', .85), ('11', 4, 'La apartamos para la\nlibreta de su empresa.', 1.25)]
def lee(n):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(VZ / f's01-vie-{n}.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); i = np.flatnonzero(np.abs(a) > .012); i0 = max(i[0] - 700, 0); return a[i0:i[-1] + 2400].copy(), i0 / SR
t = 0; F = {}; pz = []
for n, k, tx, g in G:
    a, d0 = lee(n); t += g; m = np.abs(a) > .02; pz.append((t, a / np.sqrt((a[m] ** 2).mean()) * .12)); F[n] = dict(t=t, f=t + len(a) / SR, tx=tx, k=k, w=[[w['w'], t + w['t'] - d0] for w in json.load(open(VZ / f's01-vie-{n}.json'))]); t += len(a) / SR
f = lambda n: F[n]['t']; g = lambda n: F[n]['f']
E = dict(mordida=f('02') - .22, hilo=f('03') - .08, vacia=f('04') - .30, libreta=f('05') - .50, renglon=f('06b') - .12, firmas=f('06c') - .10, marco=f('07') - .50, recado=f('08') - .14, expertos=f('09') - .16, sala=f('10') - .62, cojin=f('11') - .30, placa=g('11') + .22)
E['foco'] = E['libreta'] + .16; E['cuenta'] = [E['firmas'] + .12 + i * .135 for i in range(9)]; E['apaga'] = [g('10') + .10, g('10') + .42, g('10') + .74]; E['logo'] = E['placa'] + .85; E['fin'] = E['logo'] + 2.75; E['reloj'] = f('09') + 1.35
N = int(E['fin'] * SR); L = np.zeros((N, 2)); X = np.zeros((N, 2))  # seco y envio al eco
def pon(t, a, g=1., pan=0., eco=.5):
    i = max(int(t * SR), 0); a = a[:max(N - i, 0)]
    for c, p in ((0, np.sqrt(.5 * (1 - pan))), (1, np.sqrt(.5 * (1 + pan)))): L[i:i + len(a), c] += a * g * p * 1.414; X[i:i + len(a), c] += a * g * p * 1.414 * eco
def ir(d, hi): x = np.stack([ru(d), ru(d)], 1) * np.exp(-ti(d) * 6.9 / d)[:, None]; x[:int(.012 * SR)] *= .2; y = np.stack([bp(x[:, c], 220, hi, 1) for c in (0, 1)], 1); return y / np.sqrt((y ** 2).sum(0))
SALA = ir(1.9, 4200)
# voz de aparatito: banda de bocina, algo de cuerpo para que se entienda en el celular
V = np.zeros(N)
for t0, a in pz: i = int(t0 * SR); a = a[:N - i]; V[i:i + len(a)] += a
en = np.sqrt(lp(V ** 2, 9, 1).clip(1e-9)); V *= (np.maximum(en, .05) / .12) ** -.35; b = bp(V, 330, 5200, 2); b = b + .55 * bp(b, 1300, 2800, 1); b = np.tanh(b * 3.2) / 3.2; V = .82 * b + .34 * hp(V, 140); V *= .12 / np.sqrt((V[np.abs(V) > .015] ** 2).mean())
# ambiente: aire de sala y murmullo sin palabras (ruido con formantes que se mueven)
for c in (0, 1): L[:, c] += (lp(ru(E['fin'] + .1)[:N], 260) * .010 + bp(ru(E['fin'] + .1)[:N], 300, 900) * .0022)
x = np.arange(N) / SR
for q in range(7):
    f0 = r.uniform(105, 215); silb = np.repeat(r.uniform(0, 1, int(E['fin'] * 4.6) + 3) ** 1.4 * (r.uniform(0, 1, int(E['fin'] * 4.6) + 3) > .28), int(SR / 4.6))[:N]; silb = lp(np.pad(silb, (0, max(0, N - len(silb)))), 7, 1); fr = f0 * (1 + .06 * lp(ru(E['fin'] + .1)[:N], 2, 1) * 60); s = np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)) * .5; s = bp(s, *(sorted(r.uniform(280, 640, 2) + (0, 160))), 1) + .4 * bp(s, 1000, 1500, 1); pa = r.uniform(-.8, .8); s = s * silb * .010
    X[:, 0] += s * (1 - pa); X[:, 1] += s * (1 + pa)
# efectos
def ding(v=1.): # pitido de audioguia: dos tonos
    o = np.zeros(int(.34 * SR))
    for t0, fq in ((0, 1318.5), (.105, 1760.)): t_ = ti(.22); s = (np.sin(2 * np.pi * fq * t_) + .25 * np.sin(4 * np.pi * fq * t_)) * np.minimum(t_ * 400, 1) * np.exp(-t_ * 17); i = int(t0 * SR); o[i:i + len(s)] += s
    return o * v
def tacon(v=1.): t_ = ti(.16); return (np.sin(2 * np.pi * 190 * t_ * (1 + .5 * np.exp(-t_ * 90))) * np.exp(-t_ * 55) + bp(ru(.16), 900, 4600) * np.exp(-t_ * 95) * .9) * v
def clac(): t_ = ti(.30); return (np.sin(2 * np.pi * 92 * t_ * (1 + np.exp(-t_ * 60))) * np.exp(-t_ * 20) + bp(ru(.30), 700, 5200) * np.exp(-t_ * 70) + .5 * np.r_[np.zeros(int(.045 * SR)), bp(ru(.255), 1500, 6000) * np.exp(-ti(.255) * 110)][:len(t_)])
for n in ('mordida', 'marco', 'sala'): pon(E[n] + .02, ding(), .085, 0, .35)
pon(.02, ding(), .07, 0, .4); pon(E['libreta'], ding(), .085, 0, .35); pon(E['foco'], clac(), .42, -.2, .7)
def pasos(a, b, pan0, pan1, v=.16, c=.52):
    for j, q in enumerate(np.arange(a, b, c)): k = (q - a) / max(b - a, .1); pon(q + r.uniform(-.015, .015), tacon(r.uniform(.8, 1.1)), v, pan0 + (pan1 - pan0) * k, .9)
pasos(.75, 2.6, -.7, .1); pasos(E['hilo'] + .1, E['vacia'], -.4, .5, .13); pasos(E['marco'] + .1, E['recado'], .6, 0, .12); pasos(E['sala'] + .1, E['apaga'][0] - .1, -.5, .2, .17)
# estambre que se jala, firmas, papel y reloj
t_ = ti(E['vacia'] - E['hilo']); pon(E['hilo'], bp(ru(E['vacia'] - E['hilo'])[:len(t_)], 500, 2600) * np.sin(np.pi * t_ / t_[-1]) * (.6 + .4 * np.sin(2 * np.pi * 7 * t_)), .035, 0, .3); pon(E['vacia'] + .02, tacon(), .10, .2, .5)
for i, q in enumerate(E['cuenta']): t_ = ti(.05); pon(q, (np.sin(2 * np.pi * (880 * 2 ** (i / 24)) * t_) + bp(ru(.05), 2000, 7000) * .8) * np.exp(-t_ * 90), .10, -.3 + .07 * i, .3)
for q in np.arange(E['renglon'] + .1, E['firmas'] - .1, .30): t_ = ti(.20); pon(q, bp(ru(.20), 2200, 7500) * np.sin(np.pi * t_ / .2) * (.5 + .5 * np.sin(2 * np.pi * 17 * t_)), .030, .2, .2)
for q in np.arange(E['expertos'] + .2, E['sala'] - .15, .5): t_ = ti(.04); pon(q, bp(ru(.04), 2400, 6000) * np.exp(-t_ * 160), .22, .4, .8)
for i, q in enumerate(E['apaga']): pon(q, clac(), .46 - .05 * i, (-.5, .5, -.2)[i], .9)
pon(E['logo'], clac(), .30, 0, .7); pon(E['logo'] + .12, ding(.8), .07, 0, .5); pon(E['cojin'] + .05, tacon(), .10, 0, .6)
eco = np.stack([fftconvolve(X[:, c] + .30 * V, SALA[:, c])[:N] for c in (0, 1)], 1); M = V[:, None] + L * 1.15 + eco * .55; M *= np.interp(x, [0, .02, E['fin'] - .45, E['fin']], [0, 1, 1, 0])[:, None]; M = np.tanh(M * 1.5) / 1.5
w = wave.open(str(T / 'crudo.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M / np.abs(M).max() * .8, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
med = lambda f_: json.loads((lambda s: s[s.rindex('{'):])(subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f_), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr)); ga = -14 - float(med(T / 'crudo.wav')['input_i'])
for _ in range(2):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(T / 'crudo.wav'), '-af', f'volume={ga:.2f}dB,alimiter=limit=.80:attack=3:release=60:level=0', '-ar', '48000', str(T / 'mezcla.wav')], check=True); m = med(T / 'mezcla.wav'); ga += -14 - float(m['input_i'])
json.dump(dict(ev=E, fr=F), open(T / 'tiempos.json', 'w'), ensure_ascii=False, indent=1, default=float); print({k: np.round(v, 2).tolist() for k, v in E.items()}, m['input_i'], m['input_tp'])
