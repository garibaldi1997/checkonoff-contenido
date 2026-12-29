"""Junta cuadros 3D, letreros y sonido. python reel.py <trabajo> <esc> [t1 t2 ...]   (con tiempos: solo hoja de prueba)"""
import functools, http.server, json, multiprocessing as mp, os, pathlib, shutil, subprocess, sys, threading
AQ = pathlib.Path(__file__).resolve().parent; FPS, N = 30, int(os.environ.get('N', 2))
def tanda(a):
    pt, ini, fr, cu, mapa, idx = a
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium'); g = b.new_page(viewport={'width': 1080, 'height': 1920}); g.on('pageerror', lambda e: print('error:', e)); g.add_init_script(ini); g.goto(f'http://127.0.0.1:{pt}/index.html'); g.wait_for_function('window.LISTO', timeout=60000)
        for i, t in idx: g.evaluate(f'render({t},"/c/f{mapa[min(int(round(t * FPS)), len(mapa) - 1)]:05d}.jpg")'); g.screenshot(path=f'{fr}/f{i:05d}.jpg', type='jpeg', quality=95)
        b.close()
if __name__ == '__main__':
    w = pathlib.Path(sys.argv[1]).resolve(); cu = w / f'c{sys.argv[2]}'; pr = [float(x) for x in sys.argv[3:]]; fr = w / ('prueba' if pr else 'final'); shutil.rmtree(fr, ignore_errors=True); fr.mkdir(); sys.argv = ['x', str(w)]
    import guion as G
    T = dict(G.D, ev=dict(G.EV, chat=G.CH, escribe=G.ES, cae=[G.CU, G.PU])); ini = 'window.T=' + json.dumps(T) + ';window.H=' + open(w / 'homografia.json').read(); mapa = json.load(open(cu / 'mapa.json'))
    class Q(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, p): return str(cu / p[3:]) if p.startswith('/c/') else super().translate_path(p)
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(AQ))); threading.Thread(target=s.serve_forever, daemon=True).start()
    L = list(enumerate(pr or [i / FPS for i in range(int(round(G.DUR * FPS)))]))
    TR = [tuple(map(float, x.split('-'))) for x in os.environ.get('TRAMOS', '').split(',') if x]  # el resto sale de BASE (reel ya hecho)
    if TR and not pr: subprocess.run(['ffmpeg', '-v', 'error', '-i', os.environ['BASE'], '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24', '-start_number', '0', str(fr / 'f%05d.png')], check=True); L = [x for x in L if any(a <= x[1] <= b for a, b in TR)]
    with mp.get_context('spawn').Pool(N) as po: po.map(tanda, [(s.server_port, ini, str(fr), str(cu), mapa, L[k::N]) for k in range(N)])
    if pr:
        from PIL import Image
        c = 6; A, B = 324, 576; h = Image.new('RGB', (A * c, B * ((len(pr) + c - 1) // c))); [h.paste(Image.open(fr / f'f{i:05d}.jpg').resize((A, B), Image.LANCZOS), (i % c * A, i // c * B)) for i in range(len(pr))]; h.save(w / 'hoja.jpg', quality=90); sys.exit()
    if TR:
        for q in fr.glob('*.jpg'): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(q), '-pix_fmt', 'rgb24', str(q.with_suffix('.png'))], check=True)
    ext = 'png' if TR else 'jpg'; L = range(int(round(G.DUR * FPS)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(fr / f'f%05d.{ext}'), '-i', str(w / 'mezcla.wav'), '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '17', '-maxrate', '12M', '-bufsize', '18M', '-preset', 'medium', '-threads', '2', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', '-shortest', str(w / 'reel.mp4')], check=True); print('ok', len(L) / FPS)
