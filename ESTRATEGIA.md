> **Desde el 28/12/2026 manda `equipo/README.md`.** Los moldes creativos de este archivo (8 piezas, cierre GUÍA, hashtags fijos, todo en v3) son referencia, no obligación. Los límites legales, de fotos, de marca y de anuncios siguen vigentes.

# Estrategia de contenido · CheckONOFF

**Meta:** 100,000 seguidores de RRHH en Instagram y Facebook, convertidos en pruebas gratis de 14 días en checkonoff.mx.

## Identidad visual (usar SIEMPRE)
Colores tomados del logo oficial (`marca/logo-checkonoff.png`, ícono en `marca/icono-checkonoff.png`):
| Uso | Color |
|---|---|
| Azul marino (fondos oscuros, texto) | `#111C3B` |
| Azul (cambios de ley, tablas) | `#0A4E94` |
| Verde (marca, "ON", CTA, cumplimiento) | `#34B614` · claro `#7DD818` |
| Rojo ("OFF", errores, alertas, multas) | `#E21B20` |
| Blanco / fondo claro | `#FFFFFF` · `#F2F6FB` |
| Negro | `#000000` |

## Fotos: nunca repetir (indicación del dueño, 23/10/2026)
- **Ninguna foto se repite**, en ninguna pieza ni marca. Una misma persona o sesión de fotos solo puede volver como "personaje ocasional", **máximo 1 vez cada 30 días**.
- La biblioteca `plantillas/hq/` ya está toda usada: cada pieza nueva lleva fotos NUEVAS de Unsplash (personas mexicanas/latinas, en empresas).
- Antes de usar una foto: `python scripts/fotos.py revisar foto.jpg --fotografo "<autor Unsplash>"` (rechaza la misma foto aunque cambie de nombre o recorte, y la misma sesión antes de 30 días). Al usarla: `python scripts/fotos.py usar foto.jpg <id-pieza> --unsplash <id> --fotografo "<autor>"`. Registro en `estado/fotos_usadas.json` (se sube con cada commit).
- El script no reconoce a la misma persona en OTRA foto: antes de elegir, arma una hoja de contacto con las fotos usadas en los últimos 30 días (`python scripts/fotos.py lista`) y compárala con Read; si la persona ya salió, elige otra. Evita usar dos fotos del mismo fotógrafo en 30 días.

## Público y formatos (indicación del dueño y métricas, 23/10/2026)
- **Todo el contenido va dirigido a las EMPRESAS** (dueños, gerentes, RRHH, nómina, supervisores), nunca a los empleados: se habla de obligaciones, costos, riesgos y soluciones de la empresa, no de "tus derechos como trabajador". Si un tema es un derecho del trabajador, se cuenta como lo que la empresa debe cumplir.
- Métricas al 23/10: carruseles 7.9 de alcance promedio, reels 1, imágenes 0.5, historias 0 (sin seguidores nadie las ve).
- **Historias pausadas** hasta tener 100 seguidores.
- **Más reels con historia del día a día de RRHH** (jueves de quincena, hora de comida, inspección, el que llega tarde, el Excel FINAL_v7) con gancho en el primer segundo y los efectos de `plantillas/efectos`.
- Se mantiene el carrusel de mediodía; las imágenes sueltas bajan al mínimo.
- Semana tipo: carrusel diario 12:00, "Para RRHH" (mini carrusel) 15:00 de lunes a viernes, 1 reel con historia diario a las 18:00 (alternando voz de mujer y hombre), máximo 1 imagen suelta por semana.

## Aprendizajes semana 43 (21–25 oct 2026) · aplicados en la semana del 26 oct
- **Alcance:** carruseles 7 de alcance promedio, reels 1, imágenes 1 (38 posts medidos). Instagram sigue sin seguidores (0–1): el algoritmo casi no reparte.
- **Los 2 mejores posts de la historia** ("¿Tu turno es vespertino?" 52 y "¿El reloj checador ya es obligatorio?" 39) tenían **portada tipográfica**: pregunta-mito grande sobre azul marino, palabra clave en rojo, respuesta corta en verde ("No existe", "Ya está en la ley") y botón "Desliza". Desde que pasamos a portadas con foto (semana 43) el alcance bajó.
- **Prueba A/B de esta semana:** los 5 "Para RRHH" y 4 carruseles de mediodía vuelven a la portada tipográfica (con el logo abajo, nunca arriba); 3 carruseles mantienen la portada con foto. El domingo 1/11 se compara alcance, guardados y compartidos de cada grupo y se queda el formato ganador.
- **Reels:** 7 reels con efectos (plantilla por escenas `plantillas/efectos/reel_spec.html` + `armar_reel.py`), voces Dalia/Jorge alternadas.
- **Meme de humor** (formato que llegó a 10,015 impresiones en LinkedIn) se prueba también en Instagram y Facebook el jueves.

## Referencia: "nota a mano" de Alexis Ibarra (LinkedIn, 26/10/2026)
Post de una headhunter: 48 reacciones, 4 comentarios y 3 compartidos en 3 h (nuestro mejor post personal: 6 reacciones).
- **Imagen:** hoja de libreta con "ASUNTO:", letra a mano, frase central con resaltador rosa, 4 flechas con resaltador amarillo y firma en óvalo. Se siente escrita por una persona, no por una marca.
- **Tema:** un dilema donde todos tienen opinión ("¿Regresarías a una empresa de la que renunciaste?"), con postura personal clara pero equilibrada.
- **Texto:** pregunta en la primera línea, párrafos de 1–2 renglones, "desde mi experiencia…", cierre con "¿Tú qué opinas?" y al final una oferta de su servicio.
- **Lo aplicamos:** plantilla `P.nota_control` en marca_personal/render_marca2.js (letra Kalam). Serie semanal de "nota a mano" con un dilema de RRHH (los viernes en el LinkedIn personal), postura propia + pregunta de opinión + "comenta GUÍA" como llamado (comentarios en lugar de enlace).

## Aprendizaje: meme de humor laboral en LinkedIn (dato del dueño, 25/10/2026)
El post del 22/10 "Jueves de realidad con humor" (diálogo Jefe/Yo + cara expresiva en primer plano + remate en la foto) en el LinkedIn personal llegó a **10,015 impresiones**: el mayor alcance de todo el contenido (las páginas de empresa rondan 7–100). Pero solo 6 reacciones y 0 comentarios (0.06 %).
- **Qué funcionó:** situación que todo RRHH reconoce, diálogo corto de 4 líneas, cara con emoción fuerte, remate legible en la imagen, fondo blanco limpio. LinkedIn reparte mucho más el perfil personal que la página.
- **Qué falló:** el CTA ("cuéntame tu anécdota") pide exponerse en público contra su jefe; nadie comenta. Y no había camino a nada (ni grupo ni prueba).
- **Reglas desde ahora:**
  1. Serie fija **"Jueves de realidad con humor"** cada jueves 7:40 en el LinkedIn personal, mismo formato (marca_personal/render_marca2.js → P.humor_*), un tema de RRHH distinto cada semana con dato legal verificado en el texto.
  2. CTA de baja fricción: responder con una letra (A/B/C) o una palabra, nunca "cuéntame tu anécdota".
  3. Sin enlaces en el texto (LinkedIn baja el alcance); el dueño pone el enlace del grupo de WhatsApp en el primer comentario.
  4. Probar el mismo formato meme en Instagram/Facebook de CheckONOFF 1 vez por semana (como imagen suelta o carrusel de 2 láminas) y comparar.
  5. Foto: cara expresiva en primer plano, nunca repetida.

## Solo el negocio, nunca la persona (indicación del dueño, 21/10/2026)
- El contenido de la marca **nunca habla del dueño**: sin nombre, sin "soy el doctor…", sin su foto ni su cargo, ni en textos, ni en imágenes, ni en voz en off.
- Los cierres de reels hablan del producto (qué resuelve) y terminan con guardar/compartir + logo al centro.

## Reels: efectos obligatorios (indicación del dueño, 22/10/2026)
- Todos los reels usan `plantillas/efectos/efectos.js` (10 efectos: orbit, frame break, UI world, digital zoom, phone mockup, headline wall, zoom through, chart grow, doodle boil, glass type): mínimo 4 por reel, cambio de escena cada 2–4 s, voz de Edge alternando mujer/hombre (nunca la voz del dueño, indicación del 22/10/2026) y subtítulos palabra por palabra. Detalle en `plantillas/efectos/README.md`.

## Logo (indicación de Garibaldi, 19/10/2026)
- **Nunca el logo en la parte superior** de posts, carruseles, historias ni reels: se ve feo.
- En feed: logo pequeño abajo a la derecha (como `premium_base.js`) o solo en la última lámina.
- En reels: sin logo durante el video; el logo grande va solo en la pantalla final de CTA.
- En historias: logo pequeño abajo, por encima de la zona segura inferior.

## Estándar de calidad visual (referencias: Humand, Bain LATAM, Mandü/Visma, Experiencia SET)
1. **Una sola idea por portada**: titular de 5 a 9 palabras, enorme (≥ 90 px en 1080), 2 pesos tipográficos máximo; una palabra clave en color de acento.
2. **Foto real protagonista a sangre completa** (alta resolución, ≥ 1080 px), personas reales con emoción o acción; nada de ilustraciones caricaturescas ni íconos genéricos como protagonistas.
3. **Recorte de persona sobre fondo de color de marca** (estilo Mandü) o **foto con degradado oscuro para el texto** (estilo Experiencia SET).
4. **Burbujas tipo chat sobre la foto** para "dolores" (estilo Mandü: "340 CVs", "Coordinar entrevistas a las 22:40").
5. **Mucho aire**: márgenes ≥ 70 px, máximo 25 palabras por lámina, sin cajas de texto apiladas.
6. **Sistema consistente**: logo pequeño siempre abajo a la derecha (nunca arriba), contador 01/05 discreto, "Deslizá →" en la portada.
7. **Emojis**: máximo uno por lámina, nunca como ilustración principal.
8. **Tono**: gancho emocional o provocador en la portada ("Tu cliente juzga lo que ve…"), datos y ley en las láminas internas, CTA solo en la última.

## A quién le hablamos
- Gerentes y analistas de **RRHH**, responsables de **nómina** y **dueños de PyMEs** con personal operativo (manufactura, retail, restaurantes, logística, construcción, salud).
- Nunca al trabajador: los temas de ley se cuentan como *"lo que tu empresa debe cumplir"* y *"el error que te cuesta dinero"*.

## Pilares (rotan cada semana)
| Pilar | Para qué | Formato estrella |
|---|---|---|
| **Dolor de RRHH** (quincena, Excel, sucursales) | Identificación → seguidores | Reel POV / humor |
| **Cumplimiento LFT** (vacaciones, tiempo extra, faltas, reformas) | Guardados y compartidos | Carrusel educativo |
| **Reforma 40 horas** (2027-2030) | Urgencia → prospectos | Carrusel checklist + reel |
| **Producto** (WhatsApp, offline, pre-nómina) | Conversión a prueba | Carrusel demo + historia CTA |

## Ritmo semanal
- **Feed:** 1 carrusel diario a las 10:00 + 1 "¿Sabías que?" para RRHH a las 12:00 (lun-vie).
- **Reels:** 3 por semana a las 18:00 (gancho en el primer segundo, 10-16 s, texto en pantalla).
- **Historias:** 1-2 diarias a las 12:30-13:30 (pregunta, tip, aviso de nuevo post, CTA).
- **Fines de semana:** contenido ligero de cumplimiento (no venta directa).

## Cómo aprendemos (cada semana)
1. `Leer métricas` guarda diario me gusta, comentarios, compartidos y guardados de cada post en `estado/metricas.json`.
2. Cada domingo se analiza qué **formato, pilar, gancho y hora** rindió más (prioridad: guardados y compartidos > comentarios > me gusta).
3. El plan de la siguiente semana duplica lo que ganó y reemplaza lo que perdió.

## Indicadores
| Indicador | Meta inicial |
|---|---|
| Crecimiento semanal de seguidores | +5 % |
| Guardados por carrusel | creciente semana a semana |
| Clics a checkonoff.mx / mensajes "DEMO" | registrar cada semana |

## Datos verificados de la reforma (fuente: DOF 1/05/2026, carpeta "Guia 40 hrs." en Drive)
- Vigencia del decreto: 1 de mayo de 2026; mayo-diciembre 2026 es periodo de ajuste.
- Jornada máxima semanal: 48 (2026), 46 (2027), 44 (2028), 42 (2029), 40 (2030); cada 1 de enero. Sin reducir sueldos ni prestaciones.
- Tiempo extra (Arts. 66 y 68): al doble hasta 9 h/sem (2026-2027), 10 (2028), 11 (2029), 12 (2030); máx. 4 h al día en máx. 4 días; al triple solo 4 h más por semana; ordinaria + extra ≤ 12 h al día. Ya NO aplica la regla de "3 horas, 3 veces".
- Art. 69: al menos 1 día de descanso por cada 6 de trabajo.
- Art. 132 fr. XXXIV: registro electrónico obligatorio de la jornada (inicio y fin). Reglas de la STPS desde el 1/01/2027. Multa 250-5,000 UMA (Art. 994 fr. IV Bis). Prueba plena si fue acordado entre empresa y trabajador.
- Temas pendientes para contenido: acuerdo de registro electrónico, aviso de privacidad para biométricos, tope de 56 h a la semana en 2030, conciliación registro-nómina.

## Datos del negocio (fuente: checkonoff.mx y llms.txt, 14/10/2026)
- Registro con 14 días gratis, sin tarjeta: https://app.checkonoff.mx/registro-empresa
- Bot de ventas (agente IA en Dieloxia, canal CheckONOFF-Contacto): +52 440 180 2213 (https://wa.me/524401802213) · ver `bot/agente-checkonoff-contacto.md`.
- Asesor por WhatsApp: +52 333 021 3199 (https://wa.me/523330213199) · contacto@checkonoff.mx · San Luis Potosí.
- Planes (MXN por colaborador al mes + IVA): Esencial $39 (mín. 13), Profesional $59 (mín. 9), Corporativo $89 (mín. 6).
- Registro por app Android/iOS (geocercas + foto, sin internet), checador biométrico existente conectado a la nube, o bot de WhatsApp (todos los planes).
- Calculadoras: https://checkonoff.mx/calculadora-vacaciones/ (correcta) y https://checkonoff.mx/calculadora-horas-extra/ (actualizada con la reforma el 14/10/2026: usarla como imán en posts, reels y la guía).
- Páginas por industria: restaurantes, manufactura, construcción. Comparativa: alternativa a Factorial.

## Embudo de WhatsApp
- Grupo **Jornada 40 hrs MX · Comunidad RRHH**: https://chat.whatsapp.com/DyoKg8wa7IQCWzT9UgOyge (solo admins escriben; guía PDF fijada).
- Imán: `guias/guia-40-horas-checkonoff.pdf`. Usar este link en posts e historias de la reforma de 40 h.
- Límite: 1,024 miembros por grupo; al acercarse, abrir grupo 2 o pasar a Comunidad.

## Aceleradores (fuera de este repositorio)
- **Anuncios pagados** de "Enviar mensaje" a WhatsApp con la historia de la guía de 40 horas.
- **Colaboraciones** con despachos contables y creadores de contenido de RRHH.
- **Responder comentarios en la primera hora** después de cada publicación.

> El orgánico solo rara vez lleva a 100,000 seguidores en un nicho B2B; la combinación de contenido constante, anuncios a WhatsApp y colaboraciones es lo que escala.

### Personas en las fotos (indicación del cliente)
- Siempre personas con rasgos mexicanos o latinos, en escenas luminosas (no oscuras).
- Estilo aprobado: foto clara a sangre + caja de titular redondeada + burbujas tipo chat con colita (ver `plantillas/render_premium.js`).

## Aprendizajes semana 1 (14–18 oct 2026) · aplicados desde el 21 oct
- **Ganó:** carrusel con gancho de "mito de la ley" en forma de pregunta ("¿Tu turno es vespertino?", "¿El reloj checador ya es obligatorio?"), publicado a mediodía (miércoles 15:00): 52 y 38 de alcance.
- **Perdió:** imágenes sueltas en la mañana o en la noche (alcance 0–1) y reels (alcance 2–3).
- **Cambios:**
  - El carrusel del día pasa de 10:00 a **12:00** (y 14:30 el miércoles); el "Para RRHH" pasa de imagen suelta a **mini carrusel de 3 láminas** a las 14:30. Historias a las 13:15.
  - Portadas con **pregunta-mito + "Depende"** o dato con número; láminas internas con ejemplo en pesos y artículo de la LFT (más guardables).
  - Reels con **foto real a sangre** y movimiento (antes eran solo texto sobre fondo).
- **Freno principal:** 0 seguidores en Instagram y Facebook. Sin una base inicial (invitar amigos de Facebook, grupo de WhatsApp, colaboraciones o un impulso pagado pequeño), el algoritmo casi no muestra los posts.

## Reels con historia (desde 19/10/2026, referencia de la competencia de Dieloxia)
- De los 3 reels semanales, **al menos 1 es una historia con voz en off** sobre CheckONOFF (ver `plantillas/reel_historia/`): dolor real de RRHH con reloj en pantalla → caos (listas en papel, Excel, WhatsApp) → rebobinar ⏪ → "Ahora, con CheckONOFF" → producto resolviendo → final feliz → cierre con logo al centro.
- Varía el escenario cada semana: oficina de RRHH, taller/maquila, restaurante con turnos, obra, tienda con sucursales, clínica, logística/almacén, call center.
- Siempre relacionado con lo que hace CheckONOFF: checadas por app/WhatsApp/checador con foto y ubicación, sin internet, faltas/retardos/extra automáticos, pre-nómina en 1 clic, reforma 40 h y registro electrónico 2027.
- Guías para hacerlos con personajes en movimiento en Flow: `flow/`.

## Referencia: reel explicativo "¿Por qué los aviones no vuelan en línea recta?" (26/10/2026)
Reel de 67 s (cuenta de divulgación) con formato de alto alcance. Lo que copiamos es la **estructura**, no el tema:

| Seg. | Paso | En el video | Cómo lo usamos |
|---|---|---|---|
| 0–3 | **Pregunta-paradoja** | "¿Por qué los aviones no vuelan en línea recta?" | "¿Por qué tu nómina sale cara si nadie hace horas extra?" |
| 3–10 | Caso concreto con nombres | Santiago → Sydney baja hasta la Antártida | "Turno de 7 a 3 en la maquila de Juárez…" |
| 10–18 | **Giro** | "Esa vuelta es el camino más corto: 1,400 km menos" | "Esos 10 minutos diarios suman 43 horas al año" |
| 18–24 | **Culpable inesperado** | "El que te engaña es el mapa" | "El que te engaña es el Excel / la lista en papel" |
| 24–28 | **Una sola analogía física** | Aplastar la cáscara de una naranja | Una cubeta con fuga, una báscula mal calibrada |
| 28–39 | Dato comparativo que sorprende | África es 14 veces Groenlandia | "Un minuto por checada × 50 personas = 2 quincenas" |
| 39–54 | Demostración + **remate que voltea la frase** | "El avión sí va recto; el torcido es el mapa" | "Tu equipo sí cumple; el que no cuadra es el registro" |
| 54–60 | **CTA: comenta una palabra → recibe algo** | "Comenta IA y obtén…" | "Comenta **GUÍA** y te la mando" (guía 40 h por mensaje directo) |

Reglas que salen de aquí (desde la semana 45):
- Al menos 1 reel por semana es **explicativo** con esta estructura (45–60 s, ~2.6 palabras/s, voz Dalia o Jorge).
- Subtítulos con **2–4 palabras clave en caja** (en el spec del reel: `"claves": ["engaña", "torcido"]`).
- Cierre con `"cta": "GUÍA"` en la escena `cierre` → "COMENTA GUÍA" en lugar de "Guárdalo · compártelo". El texto del post debe repetir la instrucción y la guía se entrega por mensaje directo (nunca pedimos datos en comentarios).
- Una idea por reel, una analogía por reel. Nada de listas.

## Referencia: cartel con marcatexto de Alexis Ibarra (27/10/2026)
Post de LinkedIn con **545 reacciones, 7 comentarios y 54 compartidos**. Lo que más vale aquí son los compartidos: la gente lo reenvía para decirle algo a su jefe o a su equipo sin decirlo directo.
- **Imagen:** cartel sin foto, fondo crema, letra negra muy gruesa y marcatexto amarillo o rosa en las palabras que duelen ("fuera de horario", "a un bebé", "cuidador"). Lleva rayitas de dibujo, una frase corta subrayada y un remate en píldora amarilla ("No todo es urgente.").
- **Texto:**
  - Abre con una mirada personal ("No vivo en el mundo corporativo, pero mi esposo sí…").
  - Sigue con una escena que todos reconocen ("¿tienes cinco minutos?") y tres "Quizá…" seguidos, con imágenes concretas (bebé, familiar enfermo, comida en familia).
  - Equilibra con "Las empresas necesitan resultados, por supuesto. Pero…". Así no ataca a nadie y el jefe también lo comparte.
  - Cierra con una pregunta directa.
- **Por qué funciona:** es un tema de valores donde todos están de acuerdo, y la emoción va antes que el dato.
- **Cómo lo usamos:**
  - Plantilla `P.cartel_*` en `marca_personal/render_marca2.js` (fuente Nunito 900 en `marca_personal/nunito_900.woff2`, marcatexto `mk()`, rayitas `rayas()`, subrayado `subr()`).
  - 1 cartel por semana en el LinkedIn personal. Le sumamos lo que ella no tiene: el dato legal verificado (LFT art. 58, jornada = tiempo a disposición del patrón) y el ángulo de empresa.
  - Primer cartel: 28/10, "Ese WhatsApp de trabajo a las 10 de la noche…".
  - Probar el mismo formato 1 vez por semana en Instagram/Facebook de CheckONOFF, con el logo abajo y sin firma personal.
- **Semana 50 (7–11/12/2026): ajuste a 1 cartel por semana.**
  - Lunes, martes y miércoles habían quedado como carteles. Solo se queda el del lunes 7/12 (prima dominical).
  - Martes 8/12 (registro electrónico STPS desde el 01/01/2027) pasa a infografía comparativa "lista de papel vs registro electrónico".
  - Miércoles 9/12 (turno de 13 h, arts. 66 y 68 LFT) pasa a mito con foto (foto nueva, nunca usada).
- **Cartel vs otras piezas, semana 49 (30/11–4/12):**
  - Se publicaron las 5 piezas sin error: mito 48 h, infografía bono, cartel diciembre, humor gerente y nota de cierre.
  - No tenemos reacciones de LinkedIn: la API no las da y `estado/metricas.json` no tiene datos de la cuenta personal.
  - No se puede decir todavía si el cartel rinde más que las otras piezas. Pedir al dueño capturas de reacciones, comentarios y compartidos de cada post para compararlos.

## Referencia: reel "5 conectores que la mayoría no tiene instalados" (@isa.munuzuri, 27/10/2026)
- **Formato:** lista de 5 en 70 s. La mitad de arriba es una grabación de pantalla de la herramienta funcionando; la de abajo, la persona hablando a cámara. Subtítulo de una palabra clave a la vez.
- **Gancho:** "Hay 5 ___ que la mayoría no tiene y que cambian completamente lo que puedes hacer". Mezcla curiosidad ("la mayoría no lo sabe") con una promesa.
- **Cada punto, en una metáfora del cuerpo o de un oficio:** "le da ojos", "le da manos", "tu detective privado". Así se recuerda sin explicar lo técnico.
- **Cierre:** "Si quieres ___, comenta CONECTOR y te lo mando", la misma mecánica de palabra clave que ya usamos con "GUÍA".
- **Cómo lo usamos en CheckONOFF (sin la cara del dueño):**
  - Arriba, grabación de pantalla real de la app o del panel; abajo, una foto o escena con voz de Dalia o Jorge.
  - Temas: "5 funciones de CheckONOFF que casi nadie usa" (checar sin internet, geocerca con foto, prenómina en 1 clic, alertas de horas extra, checador biométrico conectado) o "5 errores al registrar la asistencia".
  - Metáforas: "la geocerca es tu portero", "la foto es tu testigo", "la prenómina es tu contador que no se cansa".
  - Cierre: "Comenta GUÍA o escríbenos GUÍA al WhatsApp".
- **LinkedIn personal:** el dueño sí puede hacer este formato a cámara.

## Variedad obligatoria en los reels (pedido del dueño, 27/10/2026: "todos los haces igual")
Los 7 reels de la semana 44 salieron con la misma plantilla (fondo azul oscuro, verde, glass, orbit y el mismo cierre). Desde ahora:
- **4 estilos visuales** en `plantillas/efectos/reel_spec.html` (campo `"estilo"` del spec):
  - `noche`: azul oscuro con brillo verde (el de antes).
  - `papel`: hoja de cuaderno, letra a mano y sello rojo.
  - `claro`: fondo blanco con manchas suaves, números grandes y chat de WhatsApp.
  - `vibrante`: un color sólido por escena (amarillo, rojo, verde, azul) con palabras gigantes.
- **Escenas nuevas:** `nota` (texto a mano que se escribe), `lista` (✓/✗), `sello`, `numero` (cifra gigante, con círculo a mano en papel), `palabra` (bloque de color) y `chat` (conversación de WhatsApp que se va escribiendo). Siguen las de antes: glass, wall, doodle, zoom, orbit, phone y chart.
- **Formatos que se alternan:**
  - Historia con personajes (`reel_historia`).
  - Explicativo con pregunta-paradoja.
  - Lista "5 cosas".
  - Chat de WhatsApp.
  - Nota a mano.
  - Pantalla dividida (app arriba, escena abajo).
  - Palabras gigantes de color.
  - POV o meme.
- **Reglas:**
  1. Nunca el mismo estilo dos días seguidos.
  2. Cada semana usa al menos 4 estilos y 4 formatos distintos.
  3. No repetir la misma secuencia de escenas.
  4. Alternar la duración (15–20 s, 25–30 s, 45–60 s).
  5. Variar el cierre (comenta GUÍA, escríbenos por WhatsApp, guárdalo, pregunta).
- **Semana 44:** el miércoles salió en papel, el jueves en claro con chat, el viernes en vibrante y el domingo en claro con números (re-render del 27/10).

## Aprendizajes del 01/11/2026: anuncio de Humand y 3 videos de referencia
**Humand (competencia, anuncio pagado):**
- Fondo de color oscuro, titular grande de producto ("La app de RR. HH. que tu empresa necesita") y un celular con la app.
- Prueba social: 4.9 en App Store y Google Play.
- En el propio anuncio, la pregunta "¿Cuántos empleados tiene su empresa?" con botones por rango. Filtra y hace que la persona se sienta aludida.

**Andrómeda (cómo decide Meta a quién mostrar un anuncio):**
- El anuncio ES la segmentación: Meta lee la imagen, el video y el texto para adivinar a quién le interesa.
- Diez anuncios con la misma foto y distinto texto, para Meta, son el mismo anuncio. Le llegan a la misma gente y cada vez salen más caros.
- Lo que funciona: cada anuncio le habla a un cliente distinto, con otra persona, otro lugar u otro formato. En los primeros segundos dice para quién es y qué problema le resuelve.
- Público abierto (Advantage+) e ideas nuevas todo el tiempo.
- **Aplicado:** campaña `personas-40h`, con 6 anuncios distintos (restaurante, planta/maquila, sucursales, negocio familiar, despachos contables, constructoras), audiencia abierta y la pregunta de colaboradores en la imagen. Usa el formulario de la guía. Se creó EN PAUSA el 01/11/2026.
- **Regla:** en cada campaña nueva, mínimo 4 creativos realmente distintos (persona, escenario, color y formato). Nunca variantes de la misma foto. Cada 2 semanas se cambian los 2 peores por ideas nuevas.

**"Instagram Agent" (habilidades para manejar Instagram):**
- Las ideas que valen: un radar que encuentra los reels que mejor funcionan en el nicho, analiza por qué funcionaron y los convierte en guiones propios; además, planear la semana y responder comentarios.
- Ya hacemos plan, métricas y guiones. Falta el **radar de tendencias**: cada semana revisar los reels con más vistas de cuentas de RRHH y nómina en México y adaptar 1 o 2 formatos.
- La API de Instagram no permite comentar automáticamente en publicaciones de otras cuentas; eso se hace a mano.

**"Granja de videos" (canal sin cara, 90 videos y 11 millones de vistas):**
- Equipo por roles:
  - Radar: avisa cuando un video hace 10 veces el promedio del nicho.
  - Guionista: gancho en el primer segundo.
  - Voz.
  - Animador: no repite ninguna escena.
  - Miniaturas: hace 10 versiones y se queda con la de más clics.
  - Publicador: sube a la hora de la audiencia.
  - Analista: si la gente se va en el segundo 3, avisa al guionista.
- El video mismo es un **diálogo** con preguntas cortas y respuestas de una palabra ("¿Y cuántas visitas?" "11 millones."). Formato nuevo para CheckONOFF: **reel de diálogo a dos voces (Dalia y Jorge)**, por ejemplo dueño y RRHH: "¿Y cuántas horas extra salieron?" "Catorce." "¿Y quién las autorizó?" "Nadie."
- **Retención:** los reels con más tiempo de vista hasta ahora son "horas extra" en estilo claro con chat (11.2 s promedio) y "sucursal WhatsApp" (124 de alcance). Si un reel baja de 3 s de retención promedio, el siguiente cambia de gancho.
- Distribución pendiente: subir los mismos reels a **YouTube Shorts** (canal de CheckONOFF), cuando el dueño cree el canal y autorice la conexión.

## Semana 45 (2–8 nov 2026): prueba "menos y mejor"
Diagnóstico al 01/11:
- 53 posts en 18 días y 1 seguidor en Instagram.
- Más de la mitad de los posts tuvo alcance de 0–1.
- Solo 1 guardado en total.
- Los únicos posts que despegaron fueron prácticos de autodiagnóstico ("multa", 68) y la sucursal por WhatsApp (124).

**Qué cambia en la semana 45:**
- 1 carrusel práctico al día (lunes a sábado, 12:00): autodiagnóstico o checklist con portada tipográfica.
- 3 reels (martes, jueves y sábado, 18:00), con estilos y formatos distintos:
  - Diálogo a dos voces (estilo claro).
  - Explicativo (estilo papel).
  - Palabras gigantes (estilo vibrante).
- Se quitan los "Para RRHH" de las 15:00 (alcance promedio ≈1).
- Cierre: "Escríbenos GUÍA al WhatsApp +52 440 180 2213" (el bot Ana) en lugar de solo "guárdalo".

**Cómo se mide el domingo 8:** alcance por post contra las semanas 43–44, y sobre todo conversaciones nuevas en el WhatsApp del bot. Si no mejora, el problema es de distribución (pauta y base de seguidores), no de volumen.

## Cambio de estrategia (06/11/2026, aprobado por el dueño: "Sí, adelante")
Datos al 05/11: 6 carruseles seguidos con alcance 0 en Instagram; reels 20 de alcance promedio (mejor: 124). "Estado de la cuenta": requisitos para recomendación ✅ (sin castigo); solo monetización marcada por "presencia establecida" (cuenta nueva). No pedir revisión aún (1 cada 90 días).
- **Instagram = solo reels**, 1 diario a las 18:00 (lun–vie). Nada de carruseles ni imágenes en IG.
- **Carruseles e imágenes → Facebook y LinkedIn.**
- Reels de historia concreta o humor (obra, restaurante, diálogo, frases), estilos rotando; nunca el mismo estilo dos días seguidos.
- Crecimiento con anuncios pagados (campaña personas-40h activa 06–13/11).
- Medir por contactos (GUÍA al WhatsApp + formularios), no solo por alcance.

## Guion de 8 piezas (obligatorio en todo reel desde el 08/11/2026)
Referencia: video "¿Cómo se arma un video corto que la gente vea hasta el final?". Orden fijo:
1. **Gancho** (0–2 s): algo que rompe el scroll (dato, acusación, número rojo).
2. **Introducción / promesa** (2–5 s): qué se lleva si se queda ("en 30 segundos te digo…").
3. **Cuerpo 1**: algo útil que no sabía.
4. **Bucle abierto**: "pero eso no es lo peor…", "y aquí viene lo interesante…" → deja una pregunta en el aire.
5. **Cuerpo 2**. 6. **Bucle abierto** (pregunta). 7. **Cuerpo 3** (la solución con CheckONOFF).
8. **Llamado a la acción**: "Escríbenos GUÍA al WhatsApp".
Cada pieza lleva su propia escena en pantalla; los bucles van en texto grande y solos.

## Aprendizajes semana 46 (09–13/11/2026)
| Reel | Formato | Alcance | Retención prom. |
|---|---|---|---|
| Obra cuadrilla | número + chat | 12 | 5.4 s |
| Diálogo 7:59 | diálogo a dos voces | 5 | 16.1 s |
| Restaurante libreta | historia (nota/sello) | 123 | 14.8 s |
| Frases "checa por otro" | lista de frases | 11 | 4.7 s |
| Horas extra triples | palabra/número (dato) | 14 | 1.6 s |

- Lo que retiene: **historias con escena concreta y diálogos** (15–16 s). Lo que no: listas y datos sueltos (1.5–5 s).
- El CTA de "guárdalo y compártelo" (12 y 13/11) no movió guardados: 0. No sirve agregarlo por agregar; el valor guardable tiene que estar en la pieza.
- Seguidores IG: 2 (sin cambio). Instagram no está generando alcance; decisión A/B pendiente del dueño.
- Semana 47: 2 diálogos + 3 historias de escena (sucursal, retardos por WhatsApp, cocinero de 13 h). Ninguna lista de datos.


## Carruseles estilo competencia en Instagram (aprobado por el dueño, 18/11/2026)
- Referencias: Humand (frase entre comillas grande sobre fondo degradado en los colores de CheckONOFF —verde #1E9A0B→#8EDB6E, etiqueta azul marino #111C3B— + objeto/pantalla; nunca el azul de Humand; serie con nombre fijo, humor de oficina) y Sesame ("Paso 1-4" con pantalla de producto y nombre de quien la usa).
- Plantilla: plantillas/competencia/render_comp.js. Series: "Historias de terror de la quincena" y "De la libreta a la prenómina en pasos".
- Desde la semana 48 se publican SOLO en Facebook y LinkedIn (2 por semana, martes y jueves 13:00). En Instagram llegaron a 0–1 personas (19 y 20/11): con 2 seguidores, IG no reparte carruseles a no seguidores. La idea de "Historias de terror de la quincena" va a Instagram en formato reel.
- Pendiente: fotos reales del equipo para la serie de personas (estilo "Creo que tengo fiebre").


## Aprendizajes semana 47 (16–20/11/2026)
| Reel | Formato | Alcance IG | Retención |
|---|---|---|---|
| Diálogo nómina $8,000 | diálogo J+D | 111 | 10.9 s |
| Cocinero 13 h | número + nota + sello | 142 | 10.1 s |
| Retardos por WhatsApp | chat | 101 | 8.5 s |
| Sucursal tres | nota/papel | 13 | 6.4 s |
| Diálogo inspector | diálogo J+D | 3 | 4.2 s |

- Los reels de escena concreta (cocinero, chat de retardos) y el diálogo con dinero en el gancho retienen 8–11 s. El diálogo del inspector (gancho sin cifra) no despegó: el gancho necesita una cifra o un problema reconocible en la primera frase.
- Carruseles estilo competencia en IG: 0 y 1 de alcance, 0 guardados. → Solo FB/LI desde la semana 48.
- 0 guardados y 0 compartidos en todo; seguidores IG siguen en 2.
- publicar.yml: todo salió; el primer intento de cada reel en IG falla y sale al reintento (video aún procesando), sin acción.


## Aprendizajes semana 48 (23–27/11/2026)
| Reel | Formato | Alcance IG | Retención |
|---|---|---|---|
| Horas triples (12 h extra) | número + nota + lista + sello | 23 | 6.9 s |
| Terror de la quincena | frases + objeto | 13 | 6.2 s |
| Diálogo vacaciones | diálogo J+D | 4 | 2.6 s |
| Comedor (art. 64) | nota/papel | 3 | 1.4 s |
| Olvido de checar | chat | 1 | 10.6 s |

- El alcance de toda la semana cayó (1–23 contra 100–140 de la semana 47). Lo que mejor aguantó: **cifra concreta en la primera frase + cuenta paso a paso** (horas triples). El chat retiene (10.6 s) pero casi no se repartió.
- El diálogo sin cifra en el gancho volvió a fallar (2.6 s): en la semana 49 no hay diálogos; regresan solo con dinero o una cifra en la primera línea.
- Carruseles en FB/LI: 0 reacciones, 0 comentarios. Se mantienen 2 por semana solo en FB/LI como material de apoyo para ventas; no consumen el espacio de Instagram.
- 0 guardados y 0 compartidos otra vez; seguidores IG siguen en 2.
- publicar.yml: 100 corridas seguidas sin error en la semana.
- Plantilla: en estilos claros (papel, claro) el efecto "palabra" salía en blanco sobre fondo claro; desde la semana 49 usa el color de texto del estilo (reel_spec.html).
- Semana 49: los 5 reels copian la estructura del de horas triples (cifra en el gancho → caso → cuenta → sello), con temas nuevos: 48 h que esconden 8 extra, "bono" que son triples, turno nocturno mal contado, gerente que no checa y costo de la hora extra 2026→2030.

## Aprendizajes semana 49 (30/11–04/12/2026)
| Reel | Estilo · formato · voz | Alcance IG | Retención |
|---|---|---|---|
| 48 h que esconden 8 extra | papel · número · mujer | 14 | 4.3 s |
| “Bono” que son triples | noche · chat · hombre | 61 | 11.2 s (1 guardado) |
| Turno nocturno | claro · nota/sello · mujer | 35 | 8.6 s |
| Gerente que no checa | vibrante · palabra · hombre | 9 | 11.0 s |
| Hora extra 2026→2030 | papel · número · mujer | 0 | — |

- **La cifra en el gancho sí sube la retención** (9–11 s en 3 de 5, contra 1–7 s en la semana 48), pero el alcance sigue bajo (0–61). El problema ya no es que se vayan: es que Instagram casi no los reparte.
- **El reel del 4/12 tuvo 0 de alcance** aunque se publicó bien (IG, FB y LI con id; archivo 1080×1920, h264/aac, 47 s, igual que los demás). Con 0 vistas a las 48 h, Instagram no lo distribuyó; no es falla de publicar.yml. Acción: el dueño revisa en la app de IG *Configuración → Estado de la cuenta* que no haya avisos de “recomendaciones”. Además, era el más largo de la semana: desde la semana 50 los reels se quedan en **≤ 45 s**.
- Chat (noche) fue el mejor de la semana en alcance y guardados; papel fue el peor dos veces. En la semana 50 papel se usa solo una vez y con lista.
- Carruseles 1/12 y 3/12 en FB: 0 reacciones, 0 comentarios, 0 compartidos. Seguidores: IG 2, FB 0 (sin cambio).

### Propuesta para subir el alcance (desde la semana 50)
1. **Primer segundo = cifra + objeto de diciembre.** La cifra aparece en el cuadro 1 (no después de una frase) y nombra algo de temporada: domingo de la posada, turno de la posada, quincena de diciembre, enero 2027. Semana 50: $125 por domingo, $29,327 de multa, 13 h en la posada, $2,250 → $1,875, “checador 12 h / recibo 8 h”.
2. **Segundo 2 = promesa corta** (“En 30 segundos te digo…”, “Mira este chat”) para que no deslicen antes del caso.
3. **≤ 45 s** y CTA solo al final; nada de “síguenos” a mitad del video.
4. **Temas de diciembre con dato verificado** (solo guias/notas-guia-40h.md): prima dominical (art. 71), topes de horas extra (arts. 66 y 68), registro electrónico desde el 01/01/2027 (art. 132 fr. XXXIV) y multas (art. 994 fr. IV Bis). El aguinaldo **no** está en las notas: no se usa hasta que se agregue con fuente.
5. **Texto del post: la primera línea repite la cifra del gancho** (es lo que se ve en el feed y en la vista previa).
6. **Medir por semana**: alcance a 48 h de cada reel; si un reel queda en 0 otra vez, se republica una versión de ≤ 35 s 5 días después con otra portada (no el mismo archivo).

### Plan semana 50 (7–11/12/2026)
| Día | Estilo | Formato | Gancho | Voz |
|---|---|---|---|---|
| Lun 7 | noche | chat | $125 por persona cada domingo de diciembre | hombre |
| Mar 8 | claro | número + nota + sello | $29,327: multa mínima por no registrar la jornada | mujer |
| Mié 9 | vibrante | número + nota + lista | 13 h en el turno de la posada; la ley ya no deja pasar de 12 | hombre |
| Jue 10 | papel | número + lista | $2,250 antes; hoy el máximo legal es $1,875 | mujer |
| Vie 11 | noche | número + nota + palabra | Tu checador dice 12 h, tu recibo dice 8 | hombre |

## Aprendizajes semana 50 (07–11/12/2026)
1. **La voz de hombre ganó con claridad**: los 3 reels con voz de hombre alcanzaron 4, 23 y 103 personas; los 2 con voz de mujer, 1 y 1 (retención 0.5–0.7 s). La semana 51 sigue alternando, pero los reels de voz de mujer llevan el gancho más fuerte de la semana y una cifra en el cuadro 1.
2. **Formato ganador: “dos números que no cuadran + pregunta”** (“Tu checador dice 12 h. Tu recibo dice 8.”): 103 de alcance, 117 vistas, 11.3 s de retención y el primer guardado. Semana 51: los 5 ganchos usan este molde (horario 8 h / checador 9 h, falta / sí vino, mixto / nocturno, checó / vacaciones, 13 h pagadas / incumple).
3. **≤ 45 s se mantiene**: los 5 reels de la semana 50 midieron 42–44 s.
4. **Carruseles solo en Facebook y LinkedIn: 0 reacciones** en los dos. Falta la respuesta del dueño sobre subirlos también a Instagram.
5. **Seguidores sin cambio** (IG 2, FB 0): el alcance viene de reels mostrados a no seguidores.

### Plan semana 51 (14–18/12/2026)
| Día | Estilo | Formato | Gancho | Voz |
|---|---|---|---|---|
| Lun 14 | linea | número | Tu horario dice 8 horas. Tu checador dice 9. ¿Quién tiene razón? | hombre |
| Mar 15 | claro | chat | El sistema dice falta. Su jefe dice que sí vino. ¿Quién tiene razón? | mujer |
| Mié 16 | vibrante | sello | Su turno es mixto de 7.5 horas. La ley dice que es nocturno. ¿Quién tiene razón? | hombre |
| Jue 17 | papel | lista | Luis checó el 26 de diciembre. En nómina, estaba de vacaciones. ¿Quién tiene razón? | mujer |
| Vie 18 | noche | palabra | Le pagaste las 13 horas completas. Aun así, incumples. ¿Cómo puede ser? | hombre |

### Marca personal · semana 51 (13/12/2026)
- Series fijas corregidas: cartel con marcatexto el miércoles 16 (fórmula completa: mirada de médico → escena → tres "Quizá…" → "Las empresas necesitan resultados, por supuesto. Pero…" con arts. 66 y 68 LFT → remate → pregunta) y nota a mano el viernes 18 ("Antes de vacaciones").
- Se quitó el "adivina el dato" del miércoles porque repetía el tema del reel (turno mixto/nocturno) y del borrador de Innova-Tec del jueves.
- Comparativa cartel vs. demás: la API no devuelve reacciones de LinkedIn personal; pedir capturas al dueño para medirlo. Semana 50 sin datos.

## ⚠️ Actualización legal 19/12/2026 · reglas STPS del registro electrónico (DOF 16/12/2026)
Ver `guias/notas-guia-40h.md` §13. Desde hoy, todo contenido (reels, carruseles, LinkedIn, grupo, bot, anuncios):
- NO decir "registro electrónico obligatorio desde el 1 de enero de 2027". Las reglas entran en vigor el 1/01/2027, pero la obligación es por tamaño: 251+ trabajadores desde el 1/05/2027 · 51-250 desde el 1/01/2029 · 11-50 desde el 1/01/2030 · micro (1-10) exentas.
- NO decir que gerentes/personal de confianza "deben checar": las reglas exceptúan a cierto personal de confianza con autonomía para organizar su tiempo. Sí se puede recomendar documentar su horario como protección.
- Lo que SÍ aplica a todas desde el 1/01/2027: jornada de 46 h y topes de horas extra. Ángulo de venta: "aunque tu fecha del registro sea 2029 o 2030, la reducción de jornada te cuesta desde enero: mide hoy".
- Para grandes empresas: urgencia real ("te quedan 4 meses: 1 de mayo de 2027").
- Anuncios pausados de campana/anuncios/*.json usan el mensaje viejo: reescribirlos antes de reactivar cualquier campaña.

## Aprendizajes semana 51 (14–18/12/2026)
| Día | Reel | Estilo · voz | Alcance IG | Vistas | Retención | Guardados |
|---|---|---|---|---|---|---|
| Lun 14 | hora de comida | linea · hombre | 22 | 28 | 19.0 s | 0 |
| Mar 15 | falta sin checar | claro · mujer | 6 | 7 | 12.4 s | 0 |
| Mié 16 | turno mixto/nocturno | vibrante · hombre | 12 | 13 | 3.2 s | 0 |
| Jue 17 | checó en vacaciones | papel · mujer | 1 | 1 | 6.1 s | 0 |
| Vie 18 | 13 h pagadas | noche · hombre | 111 | 123 | 9.0 s | 1 |
1. **Viernes + “dos datos que no cuadran + pregunta” = los dos mejores reels de la historia** (11/12: 103; 18/12: 111). Semana 52: los 5 ganchos siguen el molde y el viernes 25 se publica aunque sea Navidad.
2. **La voz de hombre sigue ganando en alcance** (22, 12 y 111 contra 6 y 1). Se mantiene la alternancia por regla, pero los temas más fuertes van en lunes, miércoles y viernes con voz de hombre.
3. **Mejor retención: 19 s** en el reel de la hora de comida (art. 64), un caso cotidiano con una regla poco conocida. Ese tema no se repite en la semana 52 para no gastarlo; el jueves usa otro “dos datos” cotidiano (checador vs. recibo).
4. **El sello del miércoles (vibrante) retuvo solo 3.2 s**: el gancho de tipo de jornada es técnico. Mejor arrancar con una consecuencia de dinero u horas.
5. **Carruseles (FB + LinkedIn): 0 reacciones y 0 compartidos otra vez.** Siguen solo en FB/LI mientras el dueño no decida si suben a Instagram.
6. **LinkedIn personal no salió del 14 al 18/12** (token vencido). publicar.yml ya lo marca como ⏸️ sin fallar la corrida (100 de 100 corridas en verde desde el 18/12).
7. **Seguidores sin cambio** (IG 2, FB 0 al 20/12).

### Plan semana 52 (21–25/12/2026) · tema fuerte: calendario del registro por tamaño + semana de 46 h para todas
| Día | Estilo | Formato | Gancho | Voz |
|---|---|---|---|---|
| Lun 21 | claro | número | Tu empresa tiene 80 personas. El registro te toca hasta 2029. ¿Entonces enero no te cambia nada? | hombre |
| Mar 22 | papel | chat | Tu turno de día baja a 46 horas en enero. Tu turno de noche, no. ¿Por qué solo uno? | mujer |
| Mié 23 | linea | diálogo | Solo 2 horas extra al día. Todas pagadas. Y aun así incumples. ¿Cómo? | hombre |
| Jue 24 | noche | nota | El checador dice 12 horas. El recibo dice cero horas extra. ¿Quién tiene razón? | mujer |
| Vie 25 | vibrante | palabra | Mismo horario que en 2026. Mismo sueldo. Y en enero ya pagas horas extra. ¿Cómo? | hombre |
- Carruseles (FB + LI, 13:00): mar 22 “Historias de terror: edición fin de año”; jue 24 “¿Cuándo te toca el registro?” en 4 pasos.
- Navidad: no hay datos sobre el 25 de diciembre en las notas de la guía, así que no se dice nada legal sobre ese día. El reel del 25 habla del 1 de enero.
- LinkedIn personal (7:40): cartel lun · adivina el dato mar · comparativa mié · humor jue · nota a mano vie. El token personal sigue vencido; se programan igual.

## Reels v3: movimiento 3D (pedido del dueño, 27/12/2026)
El dueño mandó un video con 6 skills de animación (LottieFiles, Three.js, Remotion, GSAP, HyperFrames, Impeccable) y pidió usarlas para mejorar el contenido.
- **Diagnóstico de lo anterior:** texto casi quieto sobre fondo oscuro, frases encimadas en los cambios, emojis como dibujo, 1 s de silencio entre frases.
- **Desde el 28/12/2026 TODOS los reels de CheckONOFF se hacen con `plantillas/motion/`** (leer su README antes de empezar). `plantillas/efectos` queda solo como respaldo si el motor nuevo falla.
- Se mantienen: guion de 8 piezas, molde "dos datos que no cuadran", ≤ 45 s (mejor 35–40), logo solo al cierre, voces de Edge, reglas legales de §13 de las notas.
- Cada reel lleva su propia metáfora física; no se cambia solo el texto de otro reel.
- **Medición:** comparar alcance y retención de los reels v3 contra el promedio de las semanas 51 y 52 (sin contar el 24 y 25/12 por festivos). No dar por ganador el formato con menos de 5 reels medidos.

## Aprendizajes semana 52 (21–25/12/2026)
| Día | Reel | Estilo · formato · voz | Alcance IG | Vistas | Retención | Guardados |
|---|---|---|---|---|---|---|
| Lun 21 | registro por tamaño | claro · número · hombre | 8 | 13 | 7.5 s | 0 |
| Mar 22 | turno de noche | papel · chat · mujer | 0 | 1 | 1.1 s | 0 |
| Mié 23 | dos horas extra | linea · diálogo · hombre | 2 | 2 | 2.1 s | 0 |
| Jue 24 | checador vs. recibo | noche · nota · mujer | 19 | 17 | 2.6 s | 0 |
| Vie 25 | mismo horario | vibrante · palabra · hombre | 12 | 12 | 2.4 s | 0 |
1. **Semana floja: 8 de alcance promedio y 3.1 s de retención** (semana 51: 30 y 9.9 s). Navidad pudo influir, pero lunes a miércoles ya venían bajos. Con números tan chicos no se puede culpar a un solo factor.
2. **El molde “dos datos que no cuadran” no garantiza alcance.** El viernes 25 lo usó y llegó a 12 (11/12: 103; 18/12: 111). La ventaja del viernes queda por confirmar el 1 de enero, que también es festivo.
3. **La voz no explica la diferencia:** hombre 8, 2 y 12; mujer 0 y 19. Se deja de asignar el tema fuerte por voz.
4. **La gente se va en los primeros 3 segundos** en 4 de 5 reels. Es lo que el formato v3 debe mejorar: la retención manda sobre el alcance al compararlo.
5. **Carruseles (FB + LinkedIn):** 0 reacciones y 0 compartidos en Facebook en los dos. LinkedIn no da métricas aquí.
6. **Seguidores sin cambio** al 27/12: IG 2, FB 0.
7. **Tokens de LinkedIn:** el personal sigue vencido y el de la página de CheckONOFF (también lo usan Dieloxia e Innova-Tec) venció entre el 26/12 a las 12:01 y el 27/12 en la mañana. Instagram y Facebook no dependen de él. Las 100 corridas más recientes de publicar.yml terminaron en verde.

**Base para medir los reels v3** (semanas 51 y 52 sin 24 y 25/12, 8 reels): alcance promedio 20, retención promedio 7.6 s. El reel del 18/12 (111) sube mucho ese promedio: la mediana de alcance es 7.

### Plan semana 53 (28/12/2026–01/01/2027) · tema fuerte: la primera semana de 46 horas
Todos los reels en formato v3 (`plantillas/motion/`), 18:00.
| Día | Estilo | Formato | Gancho | Voz |
|---|---|---|---|---|
| Lun 28 | v3 · bloques 3D | cuenta | 60 horas extra a la semana y nadie trabajó más. ¿Cómo? | hombre |
| Mar 29 | v3 · báscula | comparación | Dos sucursales y una sola fecha para el registro | mujer |
| Mié 30 | v3 · dominó | cadena | Diez minutos que tiran todo lo demás | hombre |
| Jue 31 | v3 · escalera | recorrido | De 48 a 40 horas, un escalón por año | mujer |
| Vie 1 | v3 · barra de chocolate de 48 cuadros | historia | "Desde hoy, tu turno de día trabaja 2 horas menos. Y le pagas exactamente lo mismo. ¿Por qué?" | hombre |
(El texto final de cada gancho está en `calendario.json`.)
- **Carruseles (FB + LI, 13:00):** mar 29 “Historias de terror: edición prenómina”; jue 31 “El primer día de alguien nuevo” en 4 pasos. Diseño nuevo: objeto grande, texto grande, sin emojis como dibujo, serie abajo y logo solo en la última lámina.
- **LinkedIn personal (7:40):** lun cartel (comida, arts. 63 y 64) · mar adivina el dato (59 horas) · mié comparativa (dos semanas de 46 h) · jue humor (el propósito) · vie nota a mano (tres propósitos). Se programan aunque el token siga vencido.
- **Innova-Tec (borradores por aprobar):** mar 29 Dieloxia en día festivo; jue 31 los 4 datos que pide la STPS.
- **Grupo:** lun dato de ley (59 h) · mié plantilla de aviso de cambio de horario · vie pregunta del turno mixto (respuesta el lunes 4: 45 horas, porque el turno de 2:00 p. m. a 9:30 p. m. tiene 1.5 h nocturnas).
- Imágenes de la semana: `node plantillas/semana53/render_imagenes.js`.

### Personas reales + 3D (pedido del dueño, 27/12/2026)
Le gustó el 3D, pero pidió no perder la esencia de personas reales. **Todo reel v3 lleva al menos una persona real** (foto recortada, mexicana o latina, nunca repetida) en el gancho y en otra escena; el 3D explica la cuenta. Los carruseles alternan: de los 2 de la semana, al menos 1 lleva persona real. Cómo se hace: `plantillas/motion/README.md`.
