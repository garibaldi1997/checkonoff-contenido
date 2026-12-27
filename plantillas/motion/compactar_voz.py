"""Recorta los silencios de la voz y corrige los tiempos: python compactar_voz.py voz/<n> [pausa_max]. Crea voz/<n>.c.wav y .c.json"""
import json, subprocess, sys, wave, numpy as np
n, mx = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .34
W = json.load(open(n + '.json')); SR = 44100
a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', n + '.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']), np.int16).astype(np.float32)
def rms(t): i = int(t * SR); return np.abs(a[max(0, i - 220):i + 220]).mean()
cortes, dt, out, prev = [], 0, [], 0
for i, w in enumerate(W):
    if i:
        fin = W[i - 1]['t'] + W[i - 1]['d']; hueco = w['t'] - fin
        # silencio real entre palabras
        q = [t for t in np.arange(fin, w['t'], .01) if rms(t) < 120]
        if hueco > mx and len(q) > 5:
            c0, c1 = q[0] + mx * .45, q[-1] - mx * .45
            if c1 - c0 > .05: cortes.append((c0, c1)); dt += c1 - c0
    out.append({**w, 't': round(w['t'] - dt, 3)})
seg = []; p = 0; f = int(.008 * SR)
for c0, c1 in cortes + [(min(len(a) / SR, W[-1]['t'] + W[-1]['d'] + .25), len(a) / SR)]:
    s = a[int(p * SR):int(c0 * SR)].copy()
    if len(s) > 2 * f: s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    seg.append(s); p = c1
o = np.concatenate(seg)
with wave.open(n + '.c.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(o.astype(np.int16).tobytes())
json.dump(out, open(n + '.c.json', 'w'), ensure_ascii=False)
print('de', round(len(a) / SR, 1), 'a', round(len(o) / SR, 1), 's')
