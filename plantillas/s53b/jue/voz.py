"""Acomoda las pausas de la voz y saca los tiempos de la escena: python voz.py <carpeta_salida>"""
import json, pathlib, subprocess, sys, wave, numpy as np
R = pathlib.Path(__file__).resolve().parents[3]; V = R / 'voz/s53b-jue-uvas'; SR = 44100; sal = pathlib.Path(sys.argv[1]); sal.mkdir(parents=True, exist_ok=True)
W = json.load(open(f'{V}.json')); a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{V}.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']), np.int16).astype(np.float32) / 32768
# v2: se recortan 25 cuadros del arranque. La escena conserva su reloj y empieza en DESDE, así los cuadros del final se reutilizan.
DESDE = 25 / 30
# (palabras de la frase, texto en pantalla, silencio después)
F = [(4, 'Cuarenta y ocho uvas.', .23), (12, 'Una por cada hora de la semana,|en el turno de día.', .82 - DESDE + .3), (4, 'Mañana se van dos.', .55), (5, 'En el veintiocho, otras dos.', .62), (2, 'Otras dos.', .66), (3, 'Y otras dos.', .72),
     (4, 'Dos mil treinta: cuarenta.', .42), (6, 'Tampoco se ve tan grave, ¿no?', .95), (1, 'Bueno.', .3), (5, 'Ahora sienta a diez personas.', .4), (4, 'Son ochenta uvas menos.', .42), (2, 'Cada semana.', .5),
     (6, 'O consigues a dos personas más,', .12), (5, 'o acomodas mejor los turnos.', .55), (3, 'Tienes tres años.', .5), (1, 'Provecho.', 0)]
assert sum(f[0] for f in F) == len(W)
out, t, i, sub, ini = [np.zeros(int(.12 * SR))], .12, 0, [], []
f8 = int(.012 * SR)
for k, (n, tx, sil) in enumerate(F):
    x, y = W[i], W[i + n - 1]; a0 = x['t'] - .07; a1 = y['t'] + y['d'] + .16
    if i + n < len(W): a1 = min(a1, W[i + n]['t'] - .03)
    s = a[int(max(0, a0) * SR):int(a1 * SR)].copy(); s[:f8] *= np.linspace(0, 1, f8); s[-f8 * 4:] *= np.linspace(1, 0, f8 * 4)
    co = 0
    if k == 1: # aire de la coma: -0.15 s
        c = int((W[i + 6]['t'] + W[i + 6]['d'] + .03 - a0) * SR); co = .15; z = s[c + int(co * SR):].copy(); s = s[:c].copy(); s[-f8 // 2:] *= np.linspace(1, 0, f8 // 2 + f8 % 2); z[:f8] *= np.linspace(0, 1, f8); s = np.concatenate([s, z])
    out.append(s); d = len(s) / SR; ini.append([t + .07, t + .07 + y['t'] + y['d'] - x['t'] - co])
    if '|' in tx:
        p, q = tx.split('|'); m = W[i + len(p.split())]['t'] - x['t'] + t - co; sub += [[t, m, p], [m, t + d + min(sil, .3), q]]
    else: sub.append([0 if k == 0 else t, t + d + min(sil, .3) - (.14 if k == 0 else 0), tx])
    t += d; g = max(0, sil - .23); out.append(np.zeros(int(g * SR))); t += len(out[-1]) / SR; i += n
for u, v in zip(sub, sub[1:]): u[1] = min(u[1], v[0])
reloj = lambda L: [[x + DESDE for x in q[:2]] + q[2:] for q in L]; ini, sub = reloj(ini), reloj(sub); sub[0][0] = 0
f = lambda k: ini[k][0]; e = lambda k: ini[k][1]
camp = [f(2) - .6, f(3) - .32, f(4) - .34, f(5) - .34]
apaga = e(15) + .35; dur = round(apaga + 2.9 + .8, 2); junta = f(10) - .25; reparte = f(12) - .1
# mira x, y, z · distancia · elevación · giro · apertura
q = f(8)
cam = [[DESDE, -11.8, 0, 40.2, 63, 63, 5, .5], [f(1) + 1.2, -12.1, 0, 40.3, 60.5, 70, 2, .5], [camp[0], -12.2, 0, 40.4, 58.5, 74, 0, .5], [f(7), -12.1, 0, 40, 57, 71, 1, .5], [q - .2, -12, 0, 39.8, 56.4, 70, 1.2, .5],
       [f(9) + .3, -8, 0, 20, 110, 60, 2, .3], [e(9) - .1, 0, 0, -13, 246, 53, 0, .2], [f(10) + .35, 0, 0, -11, 230, 53, 0, .2], [f(11) + .1, 0, 0, 7, 71, 57, -1.5, .4], [f(12) + .15, 0, 0, 5.5, 72, 56, -1.5, .4],
       [f(13) - .1, .2, 0, -36, 118, 47, 0, .4], [f(14) - .1, .5, 0, -47.5, 101, 37, 0, .5], [e(15), .5, 0, -46, 93, 36, 0, .3], [e(15) + 1.1, .5, 0, -46, 91.5, 36, 0, .3], [dur, .5, 0, -46, 91.5, 36, 0, .3]]
T = dict(desde=DESDE, cuenta=[f(1) + .05, e(1) - .15], tarjeta80=f(10) + .55, tarjetaFin=f(14) - .5, camp=camp, junta=junta, reparte=reparte, apaga=apaga, dur=dur, sub=sub, cam=cam, frases=ini)
json.dump(T, open(sal / 'tiempos.json', 'w'), ensure_ascii=False, indent=1)
o = np.concatenate(out); o = np.concatenate([o, np.zeros(max(0, int((dur - DESDE) * SR) - len(o)))])
with wave.open(str(sal / 'voz.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1) * 32000).astype(np.int16).tobytes())
print('dur', dur, 'camp', np.round(camp, 2), 'junta', round(junta, 2), 'reparte', round(reparte, 2), 'apaga', round(apaga, 2))
for (a0, a1), z in zip(ini, F): print(round(a0, 2), round(a1, 2), z[1])
