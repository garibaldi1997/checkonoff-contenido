# Reel "Museo de la Asistencia" (vie 8/01/2027)
Cuatro pedestales, una audioguía y dos expertos en sombra. Lo que siempre debe salir: nueve firmas contables ("Turno 1" a "Turno 9", una sola letra), tres piezas y una vitrina vacía.

1. `sonido.py <t>` arma la voz (`voz/s01-vie-*`), la sala y los efectos; deja `tiempos.json` y `mezcla.wav`. De ahí cuelga la imagen.
2. `texturas.py <t>/tx` pinta placas, hoja y servilleta. `tomas.sh <t> <python con bpy> 1` y `... 2` dibujan las llaves de cámara en EXR con su posición en el mundo (`escena.py`, `camaras.py`). Unas 2 h con la máquina compartida.
3. `reel.py <t> 0 1 2.5` saca cuadros sueltos; `reel.py <t>` el video. Con `ESC=.4 TOMAS=baja` sirve para probar con tomas chicas.

La cámara se mueve a 30 cuadros reproyectando esas llaves; si un borde se ve sucio, agrega una llave intermedia en `tomas.sh` o, si parpadea, dibuja esos cuadros uno por uno (función `e`; así van 4.1–5.0 s y toda la toma de la libreta). `empalma.py` mete cuadros sueltos en el video ya hecho sin tocar el resto. El barrido de luz, el conteo de renglones y los reflectores que se apagan se calculan en `reel.py`, sin volver a dibujar.
`expertos.py`: cuerpos MakeHuman (CC0) con captura CMU, por medio de `s53b/mie/gente.py`. Logo: `marca/logo-checkonoff.png` tal cual, a su tamaño original. Fuentes: Jost y Gochi Hand (OFL), Homemade Apple (Apache 2.0). Python: `bpy numba opencv-python-headless scipy pillow OpenEXR fonttools`.
