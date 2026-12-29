# Reel "Somos tres" (lun 4/01/2027)
Una panadería, un perchero de ocho ganchos y dos voces. Cuentas que siempre deben salir: 8 ganchos, 5 mandiles, 3 vacíos; al final quedan 4 mandiles.

1. `sonido.py <t>` arma la plática con `voz/s01-lun-*` (la lista `G` trae las esperas y encimados) y deja `tiempos.json` y `mezcla.wav`. De ahí cuelga toda la imagen.
2. `telas.py telas.npz` cuelga los mandiles con simulación de tela (ya viene hecho).
3. `tomas.sh <t> <python con bpy> 1` y `... 2` dibujan placas y secuencias (`escena.py`, `secuencias.py`, `texturas.py`). Unas 2 h con la máquina compartida.
4. `reel.py <t> 0 1 2.5` saca hoja de prueba; `reel.py <t>` el video.

`sombras.py`: las dos sombras y el brazo son cuerpos MakeHuman (CC0) con captura de movimiento CMU, por medio de `plantillas/s53b/mie/gente.py` (ver ahí los materiales). Fuentes OFL: Shrikhand y Rubik.
