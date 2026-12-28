"""python render.py <trabajo> [t1 t2 ...]   <trabajo> trae tiempos.json y mezcla.wav; las tomas van en ./tomas (A P B C .png/.json)"""
import functools, http.server, json, multiprocessing as mp, os, pathlib, shutil, subprocess, sys, threading
AQ = pathlib.Path(__file__).resolve().parent; FPS, N = 30, int(os.environ.get("N", 4))
def tanda(a):
    pt, ini, fr, idx = a
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium'); g = b.new_page(viewport={'width': 1080, 'height': 1920}); g.on('pageerror', lambda e: print('error:', e)); g.add_init_script(ini)
        g.goto(f'http://127.0.0.1:{pt}/index.html'); g.wait_for_function('window.LISTO', timeout=60000)
        for i, t in idx: g.evaluate(f'(async()=>{{render({t});await document.getElementById("foto").decode()}})()'); g.screenshot(path=f'{fr}/f{i:05d}.jpg', type='jpeg', quality=94)
        b.close()
if __name__ == '__main__':
    w = pathlib.Path(sys.argv[1]).resolve(); pr = [float(x) for x in sys.argv[2:]]; D = json.load(open(w / 'tiempos.json')); fr = w / ('prueba' if pr else 'frames'); shutil.rmtree(fr, ignore_errors=True); fr.mkdir()
    ini = 'window.D=' + json.dumps(D) + ';window.ESQ=' + json.dumps({k: json.load(open(AQ / f'tomas/{k}.json')) for k in 'APBC'})
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(AQ))); threading.Thread(target=s.serve_forever, daemon=True).start()
    L = list(enumerate(pr or [i / FPS for i in range(int(D['ev']['dur'] * FPS))]))
    with mp.get_context('spawn').Pool(N) as po: po.map(tanda, [(s.server_port, ini, str(fr), L[k::N]) for k in range(N)])
    if pr:
        from PIL import Image
        c = 6; W, H = 324, 576; h = Image.new('RGB', (W * c, H * ((len(pr) + c - 1) // c))); [h.paste(Image.open(fr / f'f{i:05d}.jpg').resize((W, H), Image.LANCZOS), (i % c * W, i // c * H)) for i in range(len(pr))]; h.save(w / 'hoja.jpg', quality=90); sys.exit()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(fr / 'f%05d.jpg'), '-i', str(w / 'mezcla.wav'), '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', '-shortest', str(w / 'reel.mp4')], check=True); print('ok', len(L) / FPS)
