# Empalma cuadros nuevos en el reel ya terminado, en YUV para que el resto conserve su color.  uso: python empalma.py <reel.mp4> <carpeta de NNNNN.png> <audio.wav> <salida.mp4>
import sys, subprocess as sp, pathlib, cv2
v, n, au, sal = sys.argv[1:]; W, H = 1080, 1920; Y = W * H * 3 // 2; C = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']; S = 'scale=out_color_matrix=bt709:out_range=tv'
N = {int(p.stem): p for p in pathlib.Path(n).glob('*.png')}
def yuv(p): return sp.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-i', '-', '-vf', S, '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'], input=cv2.imread(str(p))[..., ::-1].tobytes(), stdout=sp.PIPE, check=True).stdout
a = sp.Popen(['ffmpeg', '-v', 'error', '-i', v, '-map', '0:v', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=sp.PIPE)
b = sp.Popen(['nice', '-n', '10', 'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-color_range', 'tv', *C, '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', au, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-threads', '2', '-preset', 'medium', '-crf', '17', '-maxrate', '13M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', *C, '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', sal], stdin=sp.PIPE)
k = 0
while len(q := a.stdout.read(Y)) == Y: q = yuv(N[k]) if k in N else q; assert len(q) == Y; b.stdin.write(q); k += 1
b.stdin.close(); assert b.wait() == 0 and a.wait() == 0; print(k, 'cuadros,', len(N), 'nuevos')
