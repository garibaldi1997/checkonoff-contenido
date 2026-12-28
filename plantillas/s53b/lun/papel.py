"""Hoja rayada con fibra y manchas (textura de la libreta)."""
import numpy as np, pathlib; from PIL import Image, ImageFilter, ImageDraw
r = np.random.default_rng(3); W, H = 1310, 1575
n = lambda s: np.asarray(Image.fromarray((r.random((H // s + 2, W // s + 2)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)).astype(float) / 255 - .5
a = np.ones((H, W, 3)) * [238, 227, 203]; a += (n(1) * 7 + n(4) * 6 + n(160) * 16)[..., None]
im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
for y in range(270, H, 105): d.line([(0, y), (W, y)], fill=(170, 184, 200), width=3)
d.line([(150, 0), (150, H)], fill=(214, 130, 112), width=3)
im.filter(ImageFilter.GaussianBlur(.7)).save(pathlib.Path(__file__).with_name('papel.png'))
