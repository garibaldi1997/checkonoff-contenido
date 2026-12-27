# Motor de reels v3 (desde el 28/12/2026)

Reemplaza a `plantillas/efectos` para todos los reels nuevos de CheckONOFF. GSAP + Three.js, dibujado cuadro por cuadro a 30 fps. Un reel de 40 s tarda unos 3 min en salir.

## Cómo hacer un reel
1. Guion en `voz/<n>.txt` y push: el workflow genera `.mp3` y `.json`.
2. `python plantillas/motion/compactar_voz.py voz/<n>` recorta los silencios (de 47 s a 39 s en el primero) y crea `.c.wav` y `.c.json`.
3. Copia `reels/s53-lun-sesenta.js` como `reels/<n>.js` y cambia la historia. Los tiempos salen de la voz: `at('palabra', n)`.
4. Prueba: `python plantillas/motion/render.py <n> voz/<n> <carpeta> 0 1.5 3 ...` deja `hoja.jpg`. Revisa SIEMPRE el segundo 0, cada cambio de escena y el cierre.
5. Final: el mismo comando sin tiempos deja `reel.mp4`. Mira una hoja a 2 cuadros por segundo antes de subirlo. Trabaja en una carpeta temporal y copia solo `reel.mp4` a `contenido/`.

## Qué trae `mundo.js`
`persona(i)` (equipo con cara, brazos y cabeza que se mueven) · `lote(n, geo, mat)` (bloques, monedas, papeles) · `texto3d` · `titulo` (`*clave*`, `|` = salto) · `subtitulos` · `son(t, tipo)`: pop, bloque, golpe, fuera, moneda, alerta, ding.

## Reglas (sacadas de las skills LottieFiles motion-design, GSAP, Three.js, HyperFrames, Remotion captions e Impeccable)
- **La idea se ve, no solo se lee.** Cada reel tiene UNA metáfora física que se transforma: 48 bloques = 48 horas, sobran 2, se vuelven 60, se vuelven dinero. Si la escena funciona igual sin la imagen, falta imagen.
- **Cuadro 0 = portada:** la cifra y el tema completos, sin animación de entrada. Nunca vacío, nunca logo.
- **Una sola toma:** la cámara viaja; el color de fondo cambia con la historia (papel → azul → rojo → verde). Nada de disolver una frase sobre otra.
- **Cada movimiento tiene causa:** cae → aplasta → brinca → sale. Entradas `expo.out`/`back.out`, salidas `power3.in` y 40 % más cortas. Nunca lineal. Nada se queda "respirando".
- **Algo nuevo cada 2–3 s.** Ninguna imagen quieta más de 3 s.
- **Zona visible:** títulos y cifras entre y 288 y 1248; subtítulos en caja en y 1284. Abajo de 1420 solo decoración.
- **Una clave de color por título.** Sin MAYÚSCULAS sostenidas, sin emojis como dibujo, sin degradados en texto, sin brillo neón.
- **Sonido pegado a la imagen:** todo golpe visible suena.
- La pantalla del producto va plana y legible, no inclinada en 3D.
- **Variedad:** no repetir la metáfora de otro reel. Ideas: reloj gigante que aplasta el horario, báscula checador contra recibo, calendario que se deshoja, fila de camiones, dominó de retardos, rompecabezas de turnos.

## Personas reales (regla del dueño, 27/12/2026)
- `recortar.py foto.jpg gente/<n>.png` recorta a la persona; `await M.gente('./gente/<n>.png', alto)` la pone de pie en el mundo 3D, con sombra.
- **La persona real protagoniza** (gancho, dolor y cierre); los objetos 3D explican la cuenta. Los muñecos quedan solo para multitudes, nunca como protagonistas.
- Foto nueva siempre: `scripts/fotos.py revisar` y `usar`. Personas mexicanas o latinas, en su lugar de trabajo.
- La cara no se deforma ni se edita; se mueve el recorte completo. No se le inventa nombre, cargo ni testimonio.

## Licencias
Three.js: MIT. GSAP: licencia estándar gratuita. Remotion y el programa HyperFrames NO se usan para producir (Remotion cobra a empresas de más de 3 personas y HyperFrames manda datos de uso); solo se aplican sus reglas.
