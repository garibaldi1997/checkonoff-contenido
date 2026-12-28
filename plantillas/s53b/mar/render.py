"""python render.py <carpeta_salida> [t1 t2 ...]   con tiempos: solo hoja de prueba. Sin voz."""
import functools, http.server, json, multiprocessing as mp, pathlib, shutil, subprocess, sys, threading
AQ = pathlib.Path(__file__).resolve().parent; FPS, N = 30, 4
def tanda(a):
    pt, fr, idx = a
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.on('pageerror', lambda e: print('error:', e)); pg.goto(f'http://127.0.0.1:{pt}/s53b/mar/index.html'); pg.wait_for_function('window.LISTO', timeout=60000)
        for i, t in idx: pg.evaluate(f'render({t})'); pg.screenshot(path=f'{fr}/f{i:05d}.jpg', type='jpeg', quality=94)
        info = pg.evaluate('INFO'); b.close()
    return info
if __name__ == '__main__':
    sal = pathlib.Path(sys.argv[1]).resolve(); pr = [float(x) for x in sys.argv[2:]]; fr = sal / ('prueba' if pr else 'frames'); shutil.rmtree(fr, ignore_errors=True); fr.mkdir(parents=True)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(AQ.parents[1]))); threading.Thread(target=s.serve_forever, daemon=True).start()
    with mp.get_context('spawn').Pool(N) as po:
        info = po.map(tanda, [(s.server_port, str(fr), [(0, 0)])])[0]; ts = pr or [i / FPS for i in range(round(info['dur'] * FPS))]; L = list(enumerate(ts))
        po.map(tanda, [(s.server_port, str(fr), L[k::N]) for k in range(N)])
    json.dump(info, open(sal / 'info.json', 'w'))
    if pr:
        from PIL import Image
        c = 6; w, h = 324, 576; sh = Image.new('RGB', (w * c, h * ((len(pr) + c - 1) // c)))
        for i in range(len(pr)): sh.paste(Image.open(fr / f'f{i:05d}.jpg').resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
        sh.save(sal / 'hoja.jpg', quality=90); sys.exit()
    subprocess.run([sys.executable, str(AQ / 'sonido.py'), str(sal / 'info.json'), str(sal / 'mar.wav')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(fr / 'f%05d.jpg'), '-i', str(sal / 'mar.wav'), '-c:v', 'libx264', '-profile:v', 'high', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', '-t', str(info['dur']), str(sal / 'reel.mp4')], check=True); print('ok', info['dur'])
