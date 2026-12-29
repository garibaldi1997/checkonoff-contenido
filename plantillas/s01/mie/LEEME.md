# Reel "¿Quién abre el sábado?" (mié 6/1/2027)
`<t>` = carpeta de trabajo. Python con `bpy opencv-python-headless scipy pillow`; el sonido pide `praat-parselmouth`; `reel.py` pide `playwright`.
1. `texturas.py` dibuja hule, esmaltes y etiqueta en `tex/`.
2. `sonido.py <t>` corta las voces `voz/s01-mie-*`, arma la mezcla y escribe `tiempos.json`: la voz manda los tiempos.
3. `guion.py <t>` revisa con números que los vasos no se atraviesen y que el rojo termine en medio.
4. `escena.py <t> 76 9 0/2` y `… 1/2` a la vez (Blender). Solo dibuja lo que cambia; si se corta, sigue donde iba. Con `20 6` sale una prueba en 6 minutos.
5. `reel.py <t> 76` arma el video; con segundos al final, solo una hoja de prueba.
El cierre lleva el logo oficial (`tex/logo.png`, copia de `marca/logo-checkonoff.png`).
Letras OFL: Bungee y Rubik. Los vasos se mueven solos, sin mano.
Para corregir un pedazo: `TRAMOS=22.9-27.1` en `escena.py` y `reel.py` (este también pide `BASE=<reel ya hecho>`); lo demás sale del video base.
