import numpy as np
def revela(a, ex=1.0):
    """de luz lineal a pantalla: hombro suave y un poco de desaturacion en las luces"""
    a = np.maximum(a * ex, 0); l = a @ np.float32((.25, .67, .08)); k = np.clip((l - .7) / 3, 0, 1)[..., None] ** .8 * .6; a = a * (1 - k) + l[..., None] * k; a = a * .82; x = (a * (2.51 * a + .03)) / (a * (2.43 * a + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2)
