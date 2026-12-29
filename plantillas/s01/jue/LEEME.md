# Reel "Con suéter" (jue 7/01/2027)
Una calle en Blender, un perro de verdad y dos voces en la oficina. Cuentas fijas: 4 botonazos, 10:42, 3 horas. **El timbre nunca suena.**

1. `letrero.py <tx>`, `cuerpos.py <tx>` (guante y técnico) y `perro.py <foto> <isnet.onnx> <tx>`.
2. `tomas.sh <tx> <t>/tomas <python con bpy>` y `oficina.py <t>/tomas 40 100`. Unas 2 h con la máquina compartida.
3. `sonido.py <t>` arma la plática con `voz/s01-jue-*` (lista `G`) y deja `mezcla.wav` y `tiempos.json`; de ahí cuelga la imagen.
4. `reel.py <t> 0 1 2.5` saca hoja de prueba; `reel.py <t>` el video. `<t>/tx` debe apuntar a `<tx>`.

**Materiales**
- Perro: foto de Celine Lityo, licencia de Unsplash (unsplash.com/photos/wTibDJcDkyY, archivo photo-1640299039832-f2312bcda139). Se recortó con ISNet (`onnx-community/ISNet-ONNX`), se pasó de crema a café y se borró el nombre de su plaquita. No volver a usarla en otra pieza.
- Sonidos CC0 de Freesound tomados de ESC-50: ladrido de poodle (fabiopx 170015), risa (sagetyrtle 72695), pájaros (keweldog 223127). Lo demás es síntesis.
- Cuerpos MakeHuman (CC0) y captura CMU, con `plantillas/s53b/mie/gente.py`. Letra OFL: Atkinson Hyperlegible; Permanent Marker es Apache 2.0.
