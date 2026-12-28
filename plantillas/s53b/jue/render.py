"""python voz.py <sal>; python render.py <sal> [t1 t2 ...]  (con tiempos: hoja de prueba). M=muestras por cuadro, P=procesos. Reanuda si se corta."""
import functools, http.server, json, multiprocessing as mp, os, pathlib, subprocess, sys, threading, time
AQ = pathlib.Path(__file__).resolve().parent; FPS = 30; P = int(os.environ.get('P', 4)); M = int(os.environ.get('M', 6))
os.environ['CHROMIUM_WEBGL_RENDERER'] = os.environ.get('GL', 'lavapipe')
def tanda(a):
    k, puerto, T, fr, idx = a
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('EXE', '/opt/pw-browsers/chromium_headless_shell'), args=['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.set_default_timeout(300000); pg.on('console', lambda m: m.type == 'error' and print('consola:', m.text[:1500]))
        pg.add_init_script(f'window.TIEMPOS={json.dumps(T)};window.MUESTRAS={M}'); pg.goto(f'http://127.0.0.1:{puerto}/s53b/jue/index.html')
        pg.wait_for_function('window.LISTO||window.ERROR', timeout=300000); e = pg.evaluate('window.ERROR')
        if e: print(e); return None
        if k == 0: print(pg.evaluate('INFO'), pg.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e.UNMASKED_RENDERER_WEBGL)})()"), flush=True)
        for i, t in idx:
            t0 = time.time(); pg.evaluate(f'render({t})'); f = f'{fr}/f{i:05d}.jpg'; pg.screenshot(path=f + '.tmp.jpg', type='jpeg', quality=94); os.replace(f + '.tmp.jpg', f)
            if k == 0 and ((i // P) % 20 == 0 or i < 4): print(i, round(time.time() - t0, 1), 's', flush=True)
        b.close()
if __name__ == '__main__':
    sal = pathlib.Path(sys.argv[1]).resolve(); pr = [float(x) for x in sys.argv[2:]]; T = json.load(open(sal / 'tiempos.json')); fr = sal / ('prueba' if pr else 'frames'); fr.mkdir(parents=True, exist_ok=True)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    Q.extensions_map = {**Q.extensions_map, '.js': 'text/javascript'}
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(AQ.parents[1]))); threading.Thread(target=s.serve_forever, daemon=True).start()
    L = list(enumerate(pr or [i / FPS for i in range(round((T['dur'] - T['desde']) * FPS - .5))]))
    if not pr: L = [x for x in L if not (fr / f'f{x[0]:05d}.jpg').exists()]
    P = min(P, len(L)) or 1
    for vuelta in range(8): # si un proceso muere por memoria, se retoma lo que falte
        F = [x for x in L if pr and not vuelta or not (fr / f'f{x[0]:05d}.jpg').exists()]
        if not F: break
        C = mp.get_context('spawn'); ps = [C.Process(target=tanda, args=((k, s.server_port, T, str(fr), F[k::P]),)) for k in range(P)]; [p.start() for p in ps]; [p.join() for p in ps]
    if pr:
        from PIL import Image
        c = min(6, len(pr)); w, h = 360, 640; sh = Image.new('RGB', (w * c, h * ((len(pr) + c - 1) // c)))
        for i in range(len(pr)): sh.paste(Image.open(fr / f'f{i:05d}.jpg').resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
        sh.save(sal / 'hoja.jpg', quality=90)
