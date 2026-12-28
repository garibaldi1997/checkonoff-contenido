# Reel "Siete diez" (mié 30/12/2026)
Gente a contraluz tras un vidrio esmerilado. Nadie es una persona real ni una cara de IA: son cuerpos paramétricos de MakeHuman movidos con captura de movimiento de personas reales.

**Materiales (no están en el repo por peso):**
- MakeHuman, carpeta `makehuman/data` de github.com/makehumancommunity/makehuman (assets CC0) → variable `MH`.
- CMU Graphics Lab Motion Capture Database en BVH, github.com/una-dinosauria/cmu-mocap (uso libre; mocap.cs.cmu.edu, creada con fondos NSF EIA-0196217) → variable `BVH`, con los archivos juntos en una carpeta. Los clips usados están en `reparto.py` y `reel.py`.
- Python con `bpy numba opencv-python-headless scipy pillow`. Fuentes OFL en `fuentes/`.

**Pasos** (`<t>` = carpeta de trabajo):
1. `placas.sh <t>/placas` dibuja en Blender muro, letrero, reloj y piso (`escena.py`, `camaras.json`).
2. `sonido.py <t>` → `reel.py <t> pasos` → `sonido.py <t>` (la segunda vuelta pone las pisadas donde caen los pies).
3. `reel.py <t> 0 1.5 12` saca hoja de prueba; `reel.py <t>` el video.

`gente.py`: cuerpos, ropa, mochilas, gestos encima de la captura (`brazo`, `mirada`). `vidrio.py`: amanecer, sombras y esmerilado. Foto o video real: ver la nota al inicio de `reel.py`.
