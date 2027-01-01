"""El minutito: voces y sonido de cocina. python sonido.py <trabajo> -> mezcla.wav y tiempos.json
Ella: Dalia 5% mas grave. El encargado: Jorge 5% mas grave, siempre fuera de cuadro y desde la puerta. Los ruidos son sintetizados."""
import json, subprocess, sys, wave, pathlib, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
R = pathlib.Path(__file__).resolve().parents[2]; SR = 48000; rng = np.random.default_rng(3); out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True, parents=True)
def f(x, a, b=None, o=2): return sosfilt(butter(o, a if b is None else [a, b], 'high' if b is None else 'band', fs=SR, output='sos'), x)
def lp(x, a, o=2): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
def env(a, w=480): return np.sqrt(np.convolve(a * a, np.ones(w) / w, 'same') + 1e-12)
def carga(p, tono, vel): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-af', f'aresample={SR},asetrate={int(SR * tono)},aresample={SR},atempo={vel / tono:.4f}', '-f', 'f32le', '-']), np.float32).astype(float)
# tomas: inicio y dur; frases (id, archivo, quien, inicio, velocidad, pausa maxima)
TOMAS = dict(t1=0, t2a=4.1, t2b=7.267, t3r=10.5, t3c=12.1, t4r=13.967, t4c=15.3, t5=18.633, t6=23.333, t7=27.8); DUR = 31.7
G = [('e1', '01a', 'e', 1.05, 1.03, .22), ('a1', '02a', 'a', 6.40, 1., .1), ('e2', '03a', 'e', 10.85, 1.03, .14), ('a2', '04a', 'a', 16.60, 1., .1), ('e3', '05a', 'e', 17.40, 1., .30), ('e4', '06b', 'e', 23.85, 1.02, .22), ('a3', '07a', 'a', 26.05, .98, .18)]
def junta(a, mx, W, vel):
    e = env(a, 720); v = e > .006; i = np.where(v)[0]; p, q = max(i[0] - 480, 0), min(i[-1] + 1900, len(a)); m = int(mx * SR); tr = []; k = x = p
    while x < q:
        if not v[x]:
            y = x
            while y < q and not v[y]: y += 1
            if y - x > m and y < q: h = m // 2; tr.append((k, x + h)); k = y - (m - h)
            x = y
        else: x += 1
    tr.append((k, q)); o, mp = np.zeros(0), []
    for a0, a1 in tr: s = a[a0:a1].copy(); s[:240] *= np.linspace(0, 1, 240); s[-240:] *= np.linspace(1, 0, 240); mp.append((a0 / SR, a1 / SR, len(o) / SR)); o = np.r_[o, s]
    return o, [next((b + max((w['t'] + .05) / vel - a0, 0) for a0, a1, b in mp if (w['t'] + .05) / vel < a1), len(o) / SR) for w in W]
N = int(DUR * SR); tt = np.arange(N) / SR; est = lambda p: np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.414; voz = dict(e=np.zeros(N), a=np.zeros(N)); fx = np.zeros((N, 2)); fr = []
for k, ar, q, t0, vel, mx in G:
    W = json.load(open(R / f'voz/minutito-{ar}.json')); s, w = junta(carga(R / f'voz/minutito-{ar}.mp3', .95, vel), mx, W, vel); s = s / np.sqrt((s[env(s) > .02] ** 2).mean()) * .10; i = int(t0 * SR); voz[q][i:i + len(s)] += s[:N - i]; fr.append(dict(id=k, q=q, t=t0, d=round(len(s) / SR, 3), w=[dict(w=a['w'], t=round(t0 + b, 3)) for a, b in zip(W, w)]))
def ef(t, s, g=1., p=0.):
    i = int(t * SR); m = min(len(s), N - i); fx[i:i + m] += s[:m, None] * g * est(p)
def u_(d): return np.arange(int(d * SR)) / SR
def golpe(F, d, br=.5, cl=4000): u = u_(d * 7); return sum(np.sin(2 * np.pi * h * u + i) * np.exp(-u / d * (1 + .5 * i)) / (1 + i) for i, h in enumerate(F)) + lp(rng.standard_normal(len(u)), cl) * np.exp(-u / d * 3) * br
def roce(d, a=700, b=5200, e=.6): u = np.linspace(0, 1, int(d * SR)); return f(rng.standard_normal(len(u)), a, b) * np.sin(np.pi * u ** e) ** 1.5 * (1 + .5 * np.sin(u * 37))
T = TOMAS
# reloj de pared: fuerte cuando sale, lejano lo demas
for s in np.arange(.5, DUR - 3, 1.): cerca = any(T[k] - .05 <= s < T[k] + d for k, d in (('t1', 1.6), ('t3r', 1.7), ('t4r', 1.4))); ef(s, golpe((2100, 3350), .006, .8, 7000), .085 if cerca else .016, .1)
ef(.35, roce(.45), .040, -.1); ef(.98, roce(.16, 1200, 7000, .4), .065); ef(1.35, roce(.40, 900, 6000), .035)                      # se desata el mandil
so = roce(.95, 500, 3000, .5); ef(T['t2a'] + 1.0, so, .012)                          # respira
for a in (1.95, 2.35, 2.75, 3.1): ef(T['t2a'] + a, roce(.22, 800, 6500), .045, -.1)     # se amarra
ef(T['t2b'] - .25, golpe((180, 410, 760), .05, .8, 2500), .10, -.3); u = u_(1.1); ras = f(rng.standard_normal(len(u)), 1400, 6200) * np.sin(np.pi * u / 1.1) ** .8 * (.6 + .4 * np.sin(2 * np.pi * 31 * u)); ef(T['t2b'] + .35, ras, .035, -.25); ef(T['t2b'] + 1.45, golpe((520, 1270, 2210, 3120), .09, .4, 5000), .05, -.2)  # horno y charola
u = u_(3.3); chis = f(rng.standard_normal(len(u)), 3200, 10500) * (rng.random(len(u)) ** 6 * 2.2 + .35) * np.exp(-u / 1.5) * np.clip(u / .25, 0, 1); ef(T['t2b'] + .3, chis, .030, -.2)
ef(T['t4c'] + .93, golpe((430, 1010, 1730), .10, .5, 4500), .06, -.35)                     # deja la olla
for i in range(6): ef(T['t5'] + .35 + i * .52, golpe((88,), .022, 1.3, 1700), .06 * .82 ** i, .1 + .13 * i)
ef(T['t5'] + .15, roce(.5, 600, 4200), .05); ef(T['t5'] + 3.3, golpe((1500, 2600), .004, 1.2, 7000), .11, .5)    # cuelga el mandil, pasos, apagador
for a in (.15, 2.05): ef(T['t6'] + a, roce(.38, 2200, 9500, .4), .045, .25)               # papeles
# ambiente: campana, lumbre baja y refrigerador; se apaga con la luz
of = T['t5'] + 3.3; camp = np.clip((of - tt) / .35, 0, 1); dia = np.clip((tt - T['t6']) / .1, 0, 1) * np.clip((DUR - tt) / 1, 0, 1)
amb = np.stack([lp(rng.standard_normal(N), 520, 1) * .0065 + f(rng.standard_normal(N), 300, 1500, 1) * .0012 for _ in (0, 1)], 1) * (camp * 1. + .22 * dia + .10)[:, None] + (sum(np.sin(2 * np.pi * h * tt) * g for h, g in ((60, 1), (120, .7), (180, .3))) * .0016 * (.35 + .65 * camp))[:, None]
# nota grave muy discreta bajo el letrero de la cuenta y el cierre
for i in range(13):  # gis sobre el pizarron
    ef(T['t7'] + .12 + i * .085 + rng.uniform(-.015, .015), roce(.055, 1800, 8200, .4) + golpe((900,), .004, .9, 6000)[:1].sum() * 0, .050, .1)
def nota(t, h, d, g): u = u_(d); return ef(t, sum(np.sin(2 * np.pi * h * k * u) * np.exp(-u * (.7 + .5 * k)) / k ** 1.6 for k in (1, 2, 3, 4)) * np.clip(u / .006, 0, 1) * np.clip((d - u) / .2, 0, 1), g)
for t, h in ((T['t5'] + .9, 220), (T['t5'] + 2.55, 164.81), (T['t7'] + .15, 196), (T['t7'] + 1.25, 146.83)): nota(t, h, 2.1, .045)
def cuarto(s, pre, cola): n = int(.5 * SR); r = np.random.default_rng(s); h = f(r.standard_normal(n), 300) * np.exp(-np.arange(n) / SR / cola * 2.6); h[:int(pre * SR)] = 0; h /= np.sqrt((h ** 2).sum()) / .4; h[int((pre + .004) * SR)] += .25; h[int((pre + .011) * SR)] += .18; return h
IR = [cuarto(s, .006 + .002 * s, .19) for s in (0, 1)]  # azulejo: viva pero chica
def sala(x, p, seco, moj): a = est(p); return np.stack([x * a[c] * seco + fftconvolve(x, IR[c])[:N] * moj for c in (0, 1)], 1)
def cuerpo(x, g): x = f(x, 80); x = np.tanh(x * 2) / 1.9; return x - lp(x, 260) * .10 + f(x, 2600, 6000, 1) * g
m = sala(lp(cuerpo(voz['e'], .16), 7800), .42, .88, .55) + sala(cuerpo(voz['a'], .05), -.12, 1., .26) + fx + amb; m[:, 0] += fftconvolve(fx[:, 0], IR[0])[:N] * .25; m[:, 1] += fftconvolve(fx[:, 1], IR[1])[:N] * .25; m *= (np.clip((DUR - tt) / .6, 0, 1) * np.clip(tt / .02, 0, 1))[:, None]
w = wave.open(str(out / 'cruda.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m * 1.3, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
FF = ['ffmpeg', '-v', 'error', '-y', '-i']; subprocess.run(FF + [str(out / 'cruda.wav'), '-af', 'acompressor=threshold=-20dB:ratio=2.2:attack=10:release=160,volume=5dB,alimiter=limit=0.8:level=0', str(out / 'p.wav')], check=True)
def lufs(p): return float(subprocess.run(['ffmpeg', '-i', str(p), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split()[0])
vol = -14 - lufs(out / 'p.wav')
for _ in range(3): subprocess.run(FF + [str(out / 'p.wav'), '-af', f'volume={vol:.2f}dB,aresample=192000,alimiter=limit=0.715:level=0:attack=2:release=60,aresample=48000', str(out / 'mezcla.wav')], check=True); vol += -14 - lufs(out / 'mezcla.wav')
json.dump(dict(tomas=TOMAS, dur=DUR, frases=fr), open(out / 'tiempos.json', 'w'), ensure_ascii=False, indent=1)
for x in fr: print(f"{x['t']:6.2f}-{x['t'] + x['d']:6.2f} {x['id']} {' '.join(w['w'] for w in x['w'])}")
print('LUFS', lufs(out / 'mezcla.wav'))
