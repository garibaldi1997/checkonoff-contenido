"""Recorta a una persona de una foto real y le pone borde blanco de papel, para usarla en los reels v3.
  python plantillas/motion/recortar.py foto.jpg plantillas/motion/gente/<nombre>.png [alto_px=1500]
Requiere: pip install "rembg[cpu]". Antes de usar la foto: scripts/fotos.py revisar / usar."""
import sys
from PIL import Image, ImageFilter, ImageOps
from rembg import new_session, remove

ent, sal, alto = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1500
im = ImageOps.exif_transpose(Image.open(ent)).convert("RGB")
if im.height > 2200: im = im.resize((round(im.width * 2200 / im.height), 2200), Image.LANCZOS)
p = remove(im, session=new_session("isnet-general-use"), post_process_mask=True)
p = p.crop(p.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox())
p = p.resize((round(p.width * alto / p.height), alto), Image.LANCZOS)
b = max(8, alto // 110); L = Image.new("RGBA", (p.width + 4 * b, p.height + 2 * b), (0, 0, 0, 0)); L.paste(p, (2 * b, 2 * b))
a = L.getchannel("A"); borde = a.filter(ImageFilter.GaussianBlur(b * .8)).point(lambda v: min(255, max(0, (v - 18) * 9)))
F = Image.new("RGBA", L.size, (255, 255, 255, 255)); F.putalpha(borde); F.alpha_composite(L); F.save(sal, optimize=True)
print(sal, F.size)
