# Personas realistas en 3D

Cocinera de "El minutito" y todo lo necesario para reutilizarla. Se corre con `bpy` 5.3 (Cycles en CPU).

## Pasos
1. Personajes: bajar de `raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/` las carpetas `Female_Adult_11`, `Female_Adult_06` y `Chef_Female_01` (fbx, fbx `_facial` y texturas tga) a `<p3d>/rb/<nombre>/`.
2. Materiales y trastes: `python baja_ph.py <p3d>/ph textura:denim_fabric_04 modelo:brass_pot_01 ...` (lista completa en `cocina.py` y `cocinera.py`).
3. Edad de la cara: `python edad.py <p3d>/rb <p3d>/tx`.
4. Tela: `python toma2.py <p3d> a tela` y `... b tela` (1 a 2 minutos cada una; queda guardada).
5. Vapor: `python vapor.py <p3d> <p3d>/humo` (8 minutos; queda guardado).
6. Caja gris: `ESC=30 python toma2.py <p3d> a caja 1 108 12`. Mirar aquí movimiento y encuadre antes de gastar render.
7. Final por capas: `PASE=fondo` (una sola placa), `PASE=persona` y `PASE=vapor` (con `VAPOR=<p3d>/humo`), y se unen con `compone.py`.

## Qué hace cada archivo
- `persona.py`: carga, piel (color, relieve, poros, brillo y dispersión bajo la piel), gestos, cámara y luces.
- `captura.py`: pasa captura de movimiento BVH de CMU al esqueleto y fija pies y manos.
- `cocinera.py`: cabeza, filipina, paliacate, pelo de hebras, mandil y el maniquí liso contra el que choca la tela.
- `cocina.py`: cocina, horno y charola. `toma2.py`: actuación, tiempos y render. `vapor.py`: simulación. `compone.py`: unión de capas.

## Para otra persona u otra toma
Cambiar las carpetas en `cocinera()`; todos los personajes del banco comparten esqueleto, así que captura, gestos y mandil sirven igual. La actuación está en `cuadro()` (cuerpo) y `cara()` (gestos), con puntos `(segundo, valor)`.

## Fuentes y licencias
- Personajes: Microsoft Rocketbox, licencia MIT (uso comercial; conservar `LICENCIA-Rocketbox.txt`). Se usó en lugar de MakeHuman porque sus pieles y pelo no se pudieron descargar en esta máquina.
- Texturas y objetos: Poly Haven, CC0.
- Movimiento: mocap.cs.cmu.edu (clip 79_14), uso comercial permitido. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

Al publicar, marcar el video como hecho con IA: se puede confundir con una grabación.

## Avisos aprendidos
- Las texturas por coordenada de objeto nadan sobre la piel cuando el cuerpo se mueve; `reposo()` las congela.
- La tela choca contra `maniqui()`, no contra la ropa: los dobleces de la filipina la enredan.
- El Mantaflow del paquete `bpy` truena, por eso `vapor.py` trae su propio simulador.
- Costo medido en 4 núcleos: unos 8 minutos por segundo de video (persona a 65 % de resolución, ampliada a 1080x1920), más unos 20 minutos fijos por toma nueva.
- Las demás tomas de "El minutito", su sonido y el montaje están en `plantillas/minutito/`.
