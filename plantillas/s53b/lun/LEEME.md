# Reel "Si nadie se quedó" (lun 28/12/2026)
1. `papel.py` hace la hoja; `escena.py <salida> A|P|B|C 90 100` dibuja cada toma con Blender (`pip install bpy`), unos 5 a 15 min por toma. Las finales ya están en `tomas/`.
2. `sonido.py <trabajo>` arma la llamada con `voz/s53b-lun-*`: las esperas entre frases están en la lista `G`.
3. `render.py <trabajo> [segundos…]` saca la hoja de prueba o `reel.mp4`.
Foto real: cambia `tomas/A.jpg`, `P.jpg`, etc. (nota al inicio de `escena.js`).
