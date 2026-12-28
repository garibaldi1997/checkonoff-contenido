# "El plumón" (viernes 1 de enero de 2027)
Cuadro por cuadro a 12 por segundo, sin navegador: todo se calcula con numpy y OpenCV (papel, corcho, tinta que se acumula, plumón 3D, cinta).
- `PY=<python con numpy scipy opencv pillow> bash hacer.sh <salida>`; `python escena.py <salida> 0 5 12` saca sólo cuadros de prueba. Si cambias `materia.py`, usa otra carpeta de salida (ahí se guardan los materiales).
- `guion.py`: tiempos de voz, trazos y cámara; el sonido lee los mismos trazos.
- Fotos reales: `FOTO_REAL` y `MANO_REAL` en `escena.py` marcan dónde entran.
- Letra: Liberation Mono (OFL) y trazos de EMS Tech, derivada de Architects Daughter (OFL).
