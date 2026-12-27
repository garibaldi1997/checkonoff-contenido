"""Reel v3: python render.py <reel> <voz/x sin ext> <carpeta_salida> [t1 t2 ...]  (con tiempos: solo hoja de prueba)"""
import functools, http.server, json, multiprocessing as mp, pathlib, subprocess, sys, threading, shutil
R = pathlib.Path(__file__).resolve().parents[2]; AQ = pathlib.Path(__file__).resolve().parent; FPS, N = 30, 4
def pagina(p, puerto, reel, words):
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.on('console', lambda m: m.type == 'error' and print('consola:', m.text))
    pg.add_init_script('window.WORDS=' + json.dumps(words)); pg.goto(f'http://127.0.0.1:{puerto}/base.html?r={reel}')
    pg.wait_for_function('window.LISTO||window.ERROR', timeout=90000); e = pg.evaluate('window.ERROR')
    if e: raise SystemExit(e)
    return b, pg
def tanda(a):
    k, puerto, reel, words, fr, idx = a
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, pg = pagina(p, puerto, reel, words)
        for i, t in idx: pg.evaluate(f'render({t})'); pg.screenshot(path=f'{fr}/f{i:05d}.jpg', type='jpeg', quality=93)
        info = pg.evaluate('INFO'); b.close()
    return info
if __name__ == '__main__':
    reel, voz, sal = sys.argv[1], R / sys.argv[2], pathlib.Path(sys.argv[3]).resolve(); pr = [float(x) for x in sys.argv[4:]]
    words = json.load(open(f'{voz}.c.json')); fr = sal / 'frames'; shutil.rmtree(fr, ignore_errors=True); fr.mkdir(parents=True)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    Q.extensions_map = {**Q.extensions_map, '.js': 'text/javascript'}
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(AQ))); threading.Thread(target=s.serve_forever, daemon=True).start(); pt = s.server_port
    dur = words[-1]['t'] + words[-1]['d'] + 1.5; ts = pr or [i / FPS for i in range(int(dur * FPS))]; L = list(enumerate(ts))
    with mp.get_context('spawn').Pool(N) as po: info = po.map(tanda, [(k, pt, reel, words, str(fr), L[k::N]) for k in range(N)])[0]
    json.dump(info, open(sal / 'info.json', 'w'))
    if pr:
        from PIL import Image
        c = 8; w, h = 270, 480; sh = Image.new('RGB', (w * c, h * ((len(pr) + c - 1) // c)))
        for i in range(len(pr)): sh.paste(Image.open(fr / f'f{i:05d}.jpg').resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
        sh.save(sal / 'hoja.jpg', quality=90); sys.exit()
    subprocess.run([sys.executable, str(AQ / 'sonido.py'), str(sal / 'info.json'), str(sal / 'bed.wav')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', str(fr / 'f%05d.jpg'), '-i', f'{voz}.c.wav', '-i', str(sal / 'bed.wav'), '-filter_complex',
      f"[1:a]volume=1.6,apad=whole_dur={dur},asplit=2[a][b];[2:a]volume=.6[m];[m][a]sidechaincompress=threshold=0.05:ratio=5:attack=15:release=220[d];[d][b]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[o]",
      '-map', '0:v', '-map', '[o]', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', '-shortest', str(sal / 'reel.mp4')], check=True)
    print('ok', round(dur, 1), 's')
