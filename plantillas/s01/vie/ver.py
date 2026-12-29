"""python ver.py <salida.jpg> <exr>...  hoja rapida con el mismo revelado del reel"""
import sys, os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; import numpy as np, cv2, OpenEXR
from revelado import revela
def lee(f): h = OpenEXR.File(f, separate_channels=False).channels(); return h['RGB'].pixels.astype(np.float32)
if __name__ == '__main__':
    o = [np.uint8(revela(lee(f)) * 255)[..., ::-1] for f in sys.argv[2:]]; cv2.imwrite(sys.argv[1], np.hstack(o))
