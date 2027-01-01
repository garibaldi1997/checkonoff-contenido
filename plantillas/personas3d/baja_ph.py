"""Baja de Poly Haven (CC0) solo lo pedido.  python baja_ph.py <destino> modelo:<id>[:1k] textura:<id>[:2k] hdri:<id>[:1k] ..."""
import json, os, sys, urllib.request as u
def get(x): return u.urlopen(u.Request(x, headers={'User-Agent': 'curl/8'}), timeout=60).read()
D = sys.argv[1]
for a in sys.argv[2:]:
    k, n, *r = a.split(':'); J = json.loads(get(f'https://api.polyhaven.com/files/{n}')); d = f'{D}/{n}'; os.makedirs(d, exist_ok=True); L = []
    if k == 'modelo':
        g = J['gltf'][(r or ['1k'])[0]]['gltf']; L = [(g['url'], f'{n}.gltf')] + [(v['url'], p) for p, v in g['include'].items()]
    elif k == 'hdri': L = [(J['hdri'][(r or ['1k'])[0]]['hdr']['url'], f'{n}.hdr')]
    else:
        for m, s in (('Diffuse', 'color'), ('Rough', 'rugosidad'), ('nor_gl', 'normal')):
            if m in J: L.append((J[m][(r or ['2k'])[0]]['jpg']['url'], s + '.jpg'))
    for url, p in L:
        q = f'{d}/{p}'; os.makedirs(os.path.dirname(q), exist_ok=True)
        if not os.path.exists(q): open(q, 'wb').write(get(url))
    print(n, [p for _, p in L][:1], sum(os.path.getsize(f'{d}/{p}') for _, p in L) >> 10, 'KB', flush=True)
