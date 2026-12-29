# DIRECCIÓN CREATIVA · CheckONOFF, semana 1 de 2027
Cinco reels, del lunes 4 al viernes 8 de enero, 18:00, Instagram y Facebook. Son guiones y escenas: **nada está producido**. Los segundos son estimaciones, calculadas con la velocidad de las voces ya generadas en `voz/s53b-*`. Quien produce los ajusta al audio real.

## 1. Qué tomé de los datos
- **"Si nadie se quedó" (28/12), primeras 2 horas:** 156 reproducciones, alcance 119, 13.5 s de vista promedio. La semana anterior promedió alcance 8 y 3.1 s. Es un solo video y muy pronto: pista, no regla.
- **El diálogo no garantiza que lo repartan.** Nómina $8,000 llegó a 112, pero los otros cuatro diálogos de noviembre llegaron a 14 (horas fantasma), 6 (7:59), 4 (inspector) y 4 (vacaciones). Por eso hay dos diálogos y no cinco.

| Reel bueno | Quién y cuándo | Qué se tuerce |
|---|---|---|
| Cocinero 13 h (alcance 143, 10.1 s) | un cocinero, el sábado | las trece horas pasan del tope de doce |
| Mesero y libreta (124, 14.7 s) | un mesero, a la 1:20 | la libreta dice 1:00 y la llenó él |
| Sucursal por WhatsApp (124, 5.1 s) | sábado, 11 de la noche | ¿dice 8 o dice 9? |
| Nómina $8,000 (112, 11.2 s) | dueño y nómina, día de pago | nadie autorizó las horas: "se fueron quedando" |

**Lo que comparten:** una persona con oficio, una hora o cifra en la primera frase y un detalle que cambia quién tenía razón. Solo uno de los cuatro es diálogo. Cada reel de abajo cumple con las tres cosas.

**Esta semana ningún reel es sobre las 46 horas.** El límite era uno, pero la semana 53 ya le dedicó tres de cinco.

## 2. Lo que vale para los cinco
- **Voz:** hay dos voces de México en Edge TTS, Dalia y Jorge. Lo que cambia es el personaje, la velocidad y el lugar donde suena. Edge TTS está bloqueado en esta sesión: se suben los `voz/s01-*.txt` a main y `voz.yml` genera los audios.
- **Sin caras.** Se trabaja con objetos, manos y sombras. Cada concepto funciona completo sin fotos y dice dónde entraría una real.
- **Marca:** solo en los últimos 2 segundos, chica (logo de unos 60 px o un renglón). El teléfono va en el texto del post.
- **Letra:** todas son OFL y están en `@fontsource`. Subtítulos de 44 px o más, dentro de la zona visible.
- **Etiqueta de IA:** el reporte de algoritmos recomienda marcar el audio sintético que suena real, y `scripts/publicar.py` no manda hoy `is_ai_generated`. Lo decide el gerente antes del lunes.

---

## LUN 4 · "Somos tres" — diálogo hablado en una panadería
**Idea:** el dueño abre el primer lunes del año, le faltan cinco de ocho y descubre quién les dio permiso: él.

**Por qué se comparte:** la encargada se lo manda a su jefe. Todos conocen un permiso dado en el pasillo. Además es la semana de las roscas.

**Guion** (E = encargada; D = dueño)
E: Buenos días. Hoy somos tres.
D: ¿Tres? ¿Y los otros cinco?
E: De vacaciones.
D: ¿Los cinco? ¿Quién les dio permiso?
E: Usted.
D: ¿Yo? ¿A qué hora?
E: A dos, en la posada.
E: A otra, por WhatsApp. A las once de la noche.
E: Y a los otros dos, en el pasillo.
D: Pero no les dije que todos la misma semana.
E: Cada quien pidió la suya. Nadie sabía de los demás.
D: ¿Y si les hablamos?
E: No. Esas vacaciones ya son de ellos.
D: ¿Y las roscas? ¿Quién las va a amasar?
*(pausa de 1.2 s)*
E: ¿Qué talla de mandil usa usted?

**Escenas** (3D; el protagonista es un perchero)
| Segundo | Se ve |
|---|---|
| 0–2.5 | Pared de azulejo con ocho ganchos: cinco mandiles colgados y tres ganchos vacíos. Sube la cortina metálica y entra luz de mañana. Rótulo: "Lunes 4. Somos 3 de 8". |
| 2.5–9 | Acercamiento lento al perchero. Lo que dice ella sale a la izquierda; lo de él, a la derecha. |
| 9–12.5 | Corte a la mesa: harina, un rodillo y una charola de rosca vacía. "Usted." aparece solo y se queda 0.8 s en silencio. |
| 12.5–21.5 | Cada permiso cae sobre su mandil: dos vasos de ponche, un celular que marca 11:00 p. m. y dos papelitos en blanco. Son cinco objetos para cinco mandiles. |
| 21.5–33.5 | Mesa y perchero juntos; la sombra de alguien con las manos en la cintura cruza el azulejo. |
| 33.5–38 | La charola vacía. Silencio; solo zumba el refrigerador. |
| 38–40 | Una mano descuelga un mandil. |
| 40–42.5 | El gancho queda meciéndose: ya nomás cuelgan cuatro. Cierre. |

**Voz:** Dalia, práctica y sin regaño (+0 a +8 %). Jorge, dueño madrugador (+0 a +6 %). Suenan en el mismo cuarto, con eco corto de azulejo y **sin filtro de teléfono**.
**Letra:** Shrikhand en el rótulo de panadería; Rubik Medium en el diálogo.
**Paleta:** azulejo aguamarina, amarillo mantequilla, blanco harina y metal. Luz de mañana.
**Sonido:** cortina metálica, refrigerador, harina, ganchos. Sin música.
**Cierre:** en el gancho vacío, una etiqueta: "¿Quién más salió esa semana?". Abajo, chico: "CheckONOFF · las vacaciones de todos en un calendario".
**Foto real, si llega:** manos de panadero amasando, segundos 9 a 12.5. Nunca con un letrero que la ligue a una falta.

**Cuentas**
1. Permisos: 2 en la posada + 1 por WhatsApp + 2 en el pasillo = **5**.
2. Personal: 8 − 5 = **3**, contando a la encargada. El dueño no entra en los 8.
3. Mandiles: cuelgan 5 (los ausentes) y hay 3 ganchos vacíos. El dueño toma uno: 5 − 1 = **4**.
4. El 4 de enero de 2027 es lunes; el Día de Reyes cae en miércoles.
5. No se dice cuántos días de vacaciones tocan por ley: la guía no trae ese dato.

**Texto del post**
> Vacaciones del personal: el problema casi nunca es darlas, es darlas de una en una.
>
> En esta panadería son ocho. Dos pidieron permiso en la posada, una por WhatsApp a las once de la noche y dos en el pasillo. A todos les dijeron que sí. Nadie se dio cuenta de que era la misma semana, y justo la de las roscas.
>
> Antes de decir "sí, tú vete", ten tres cosas a la mano: qué días pide, quién más de su área anda fuera y quién se queda cubriendo. Y que quede escrito donde lo vean los dos.
>
> En CheckONOFF las vacaciones de todo el equipo se ven en un solo calendario. Si quieres ver cómo quedaría el tuyo, estamos en WhatsApp: +52 440 180 2213.
>
> ¿Cuántos fueron hoy en tu trabajo?
>
> #Vacaciones

---

## MAR 5 · "Queridos Reyes Magos" — carta leída, un zapato y una noche entera
**Idea:** la persona de nómina deja su carta en una bota de trabajo; no pide regalos, pide que le avisen a tiempo.

**Por qué se comparte:** sale justo la noche de Reyes y dice lo que quien hace nómina no puede decir en el grupo. Se manda con un "ya le escribí a los Reyes".

**Guion** (una voz)
Queridos Reyes Magos: soy la de nómina.
Este año me porté bien. Cuadré veinticuatro quincenas.
Y en las veinticuatro, alguien me dijo: "ahorita te mando las faltas".
No quiero oro. No quiero incienso. Y la mirra, nunca he sabido qué es.
Quiero que las faltas me lleguen el día que pasan. No el día que pago.
Y que nadie me escriba el quince, a las seis de la tarde: "se me pasó uno".
Ustedes me entienden. Trabajan de noche, y nadie les apunta las horas extra.
*(pausa)*
Posdata. ¿Ustedes a qué hora checan?

**Escenas** (una esquina de oficina con cámara fija, donde pasa la noche; se intercalan dibujos)
| Segundo | Se ve |
|---|---|
| 0–3 | Atardecer. Una bota de trabajo junto a la ventana, con una carta asomada; a un lado, agua y pasto para el camello. En el sobre: "De: Nómina". Ya se entiende sin audio. |
| 3–7 | Dibujo de crayón: 24 cuadritos que se van palomeando. |
| 7–12.7 | La ventana ya es azul. Un celular boca arriba dice "ahorita te mando las faltas"; se apaga y prende con la misma frase. |
| 12.7–18 | Crayones: una moneda, humito y un frasco con signo de interrogación. |
| 18–28.5 | De noche, dos dibujos: una falta que llega a su día del calendario; un reloj a las 6:00 con un mensaje. |
| 28.5–35 | Vuelve la bota. Tres sombras con corona pasan despacio por la pared y se detienen. |
| 35–38 | La posdata se escribe al pie de la carta. |
| 38–42 | Amanece. Agua a medias, pasto mordido y un papelito en la bota. |

**Voz:** Dalia, en confianza y casi en voz baja (+0 a +6 %), cerca del micrófono. Nada de voz de niña.
**Letra:** Kalam en la carta; subtítulo en la misma letra, sin caja.
**Paleta:** durazno de atardecer, azul petróleo de noche, crayones rojo, morado y mostaza. Sin velas ni ámbar.
**Sonido:** cajita de música original de 8 notas (nada de villancicos conocidos), grillos, tres pisadas y un sorbo de camello.
**Cierre:** el papelito, sin voz: "Entradas, 6 de enero: 3:07 · 3:08 · 3:09 a. m. **Los tres checaron.**" En letra chica, como encabezado del ticket: CheckONOFF.
**Foto real, si llega:** una mano metiendo la carta en la bota, segundos 0 a 3.

**Cuentas**
1. 2 quincenas × 12 meses = **24**.
2. Quien paga por quincena paga el 15: por eso "el quince a las seis".
3. Noche del 5 al 6 de enero: el ticket va con fecha del **6**. Tres horas distintas para tres Reyes, así nadie checa por otro.
4. "Nadie les apunta las horas extra" es broma sobre los Reyes, no un dato legal.

**Texto del post**
> Carta a los Reyes Magos de parte de quien hace la nómina. 👑
>
> No pide más sueldo ni que le cambien la computadora. Pide que las faltas, los permisos y las incapacidades le lleguen el día que pasan, y no cuando ya está cerrando.
>
> Si tú eres quien siempre dice "ahorita te las mando", hoy todavía alcanzas a portarte bien: mándale lo de esta semana antes de irte.
>
> Y si te toca hacer la nómina, ¿qué le agregarías a la carta?
>
> P. D. Para que las incidencias lleguen solas y no por mensaje, platícanos cómo le haces hoy: +52 440 180 2213, por WhatsApp.
>
> #Nómina #DíaDeReyes

---

## MIÉ 6 · "¿Quién abre el sábado?" — juego de vasitos para adivinar
**Idea:** el turno del sábado es una llave escondida bajo tres vasos; síguela y a ver si sabes quién abre, porque el que abre no lo sabe.

**Por qué se comparte:** es un reto que se puede ganar. Quien arma los turnos lo manda a su grupo, donde la última respuesta también fue un pulgar.

**Guion** (una voz, de merolico simpático)
¿Quién abre el sábado? No le pierda el ojo a la llave.
Le tocaba al rojo. Pero el rojo lo cambió con el azul.
El azul, con el amarillo.
Y el amarillo preguntó en el grupo: "¿quién me cubre?".
El rojo mandó un pulgar. Y pulgar es pulgar.
¡Ahí va, ahí va!
¿Quién abre el sábado?
*(2.4 s para pensar)*
¡El rojo!
Nomás que el rojo no sabe. Su pulgar era para la carne asada.
Un pulgar no es un cambio de turno.

**Escenas** (3D desde arriba, en una mesa con hule de flores)
| Segundo | Se ve |
|---|---|
| 0–3.5 | Tres vasos de peltre: rojo liso, azul con puntos, amarillo con raya. El rojo se levanta y enseña una llave con etiqueta "SÁB". |
| 3.5–9.5 | La llave se desliza **a la vista** de rojo a azul y de azul a amarillo. |
| 9.5–13 | Junto al amarillo cae una burbuja propia: "¿quién me cubre?". |
| 13–16.5 | Cae un pulgar. La llave pasa de amarillo a rojo. |
| 16.5–18.5 | Cuatro cambios de lugar, sin trampa (ver cuentas). |
| 18.5–22.4 | Quietos. "¿Quién?" en grande; corre un reloj de arena chiquito. |
| 22.4–23.5 | Se levanta el vaso de en medio, el rojo. Ahí está la llave. |
| 23.5–28.5 | Sube la conversación: arriba de "¿quién me cubre?" alguien había puesto "¿carne asada el sábado?". El pulgar era para esa. |
| 28.5–31 | La llave se queda sola en la mesa. |
| 31–34 | Se voltea la etiqueta. Cierre. |

**Voz:** Jorge, rápido y de feria (+8 a +16 %); baja a −4 % en la última frase.
**Letra:** Bungee, pocas palabras y grandes; subtítulos en Rubik.
**Paleta:** rosa mexicano, verde limón y los tres vasos en rojo, azul y amarillo. Es la pieza más colorida. Los patrones ayudan a quien no distingue los colores.
**Sonido:** peltre contra la mesa, güiro y palmas; en la pausa, solo el reloj de arena. Sin música de fondo.
**Cierre:** la etiqueta de la llave por detrás: "Sábado, 8:00. Abre: ______". En la esquina, chico: "CheckONOFF · turnos y coberturas".
**Foto real, si llega:** una mano real que mueve los vasos, vista desde arriba. Sin cara.

**Cuentas**
1. Turno: rojo → azul → amarillo → **rojo**.
2. Lugares al empezar: rojo, azul, amarillo.
   - Cambian 1 y 2: azul, rojo, amarillo.
   - Cambian 2 y 3: azul, amarillo, rojo.
   - Cambian 1 y 3: rojo, amarillo, azul.
   - Cambian 1 y 2: amarillo, **rojo**, azul.
   - El rojo termina **en medio**. Hay que respetar este orden cuadro por cuadro: si el truco no se puede seguir, el reel pierde la gracia.
3. El 6 de enero es miércoles: faltan tres días para el sábado 9.

**Texto del post**
> ¿Le atinaste a la primera? Pon tu respuesta antes de ver el final. 👀
>
> Los cambios de turno por mensaje tienen ese detalle: cada quien cree que ya quedó. Uno lo pasó, otro lo volvió a pasar y al último le contestaron con un pulgar que era para otra cosa.
>
> Copia esto para tu grupo:
>
> *Cambio de turno*
> *Día y hora:*
> *Le tocaba a:*
> *Lo cubre:*
> *Lo autorizó:*
>
> Si falta un renglón, todavía no hay cambio.
>
> ¿Muchos turnos y mucha gente? En CheckONOFF registras quién cubre a quién. Mándanos cómo los organizas hoy y te decimos por dónde empezar: WhatsApp +52 440 180 2213.
>
> #CambioDeTurno

---

## JUE 7 · "Con suéter" — diálogo hablado sobre una visita a domicilio
**Idea:** el cliente jura que nadie fue y el técnico jura que sí; la foto de la checada demuestra que los dos dicen la verdad.

**Por qué se comparte:** a todo el que trabaja en la calle le han dicho "nunca llegaste". Aquí el registro lo defiende, y el testigo es un perro con suéter.

**Guion** (C = coordinadora; T = técnico)
C: El cliente dice que esperó tres horas y que nadie llegó.
T: Sí llegué. Diez cuarenta y dos.
C: Dice que nunca tocaste.
T: Cuatro veces toqué el timbre. Hasta me ladró un perro.
C: ¿Cuál perro?
T: Uno café. Con suéter.
*(pausa)*
C: ¿Con suéter?
T: Rojo.
C: A ver, déjame abrir tu checada.
C: Diez cuarenta y dos. Sí es el domicilio. Y en la foto…
C: Ay, sí trae suéter.
C: Oye. ¿Y ese letrero, atrás de la planta?
T: ¿Cuál letrero?
C: No sirve el timbre.

**Escenas** (3D a pleno sol; platican en la oficina mientras vemos lo que pasó)
| Segundo | Se ve |
|---|---|
| 0–3.5 | Un portón verde menta, cerrado, en una calle con mucho sol. Rótulo: "Esperó 3 horas. Nadie llegó." |
| 3.5–8 | Sombra de alguien con gorra y mochila de herramienta. En la pantalla de su celular, 10:42. |
| 8–12 | Un dedo con guante oprime el timbre cuatro veces. Se oye el botón, **pero nunca un timbrazo**: esa es la pista. Ladrido. |
| 12–18 | Bajo el portón, solo un hocico y cuatro patas. La bugambilia tapa algo en la pared. |
| 18–21.4 | Corte a la mano de ella deslizando la lista de checadas. |
| 21.4–27 | La checada: hora, punto en el mapa y foto con el perro a medias; de él se ven gorra y hombro. |
| 27–29 | Acercamiento: perro café, suéter rojo tejido. |
| 29–34.8 | La cámara sigue de largo hasta la bugambilia. El viento mueve una rama. |
| 34.8–37 | El letrero completo: "NO SIRVE EL TIMBRE. TOQUE FUERTE". |
| 37–40 | Vuelve el portón; el perro se asoma. Cierre. |

**Voz:** Dalia duda y luego se le sale la risa (+6 a −6 %). Jorge, más joven que el dueño del lunes: tono medio punto arriba con ffmpeg, seguro y sin quejarse. Suenan en oficina, frente a frente, **no por teléfono**.
**Letra:** Atkinson Hyperlegible, abajo, con un guion largo al cambiar de persona, como en un libro.
**Paleta:** cal blanca, verde menta, bugambilia y cielo claro. El rojo se guarda para el suéter.
**Sonido:** calle de día, chicharras, botón sin timbre, ladrido, carcajada corta al final. Sin música.
**Cierre:** texto sobre el portón: "Los dos decían la verdad." Chico, abajo: "CheckONOFF · hora, lugar y foto". Mientras se ve la checada no aparece la marca.
**Foto real, si llega:** un perro real con suéter en la checada, o manos de un técnico con herramienta. Es la pieza que más gana con una foto.

**Cuentas**
1. El cliente esperó de 10:00 a 13:00 = **3 horas**.
2. La visita fue a las 10:42, dentro de esa espera (42 minutos después de las 10). Las dos versiones caben.
3. Oprimió cuatro veces: el video debe mostrar cuatro, ni una más.
4. La app registra hora, ubicación y foto, también sin internet (bot y ESTRATEGIA.md). No se afirma que la checada pruebe por sí sola un caso legal.

**Texto del post**
> "Aquí nunca vino nadie." Si tienes personal en campo, ya te la sabes.
>
> Lo difícil es que a veces nadie miente. El cliente sí esperó de diez a una. El técnico sí estuvo a las 10:42. Y el timbre llevaba quién sabe cuánto descompuesto.
>
> Con hora, ubicación y foto de la visita ya no hay que escoger a quién creerle. También le sirve al que anda en la calle: nadie le borra la vuelta.
>
> Con CheckONOFF la checada se hace desde el celular, aunque no haya señal. ¿Tienes gente visitando clientes? Cuéntanos cuántos son y te enseñamos cómo se ve su día: WhatsApp +52 440 180 2213.
>
> Y sí, el perro está bien. 🐕
>
> #PersonalEnCampo #ServicioTécnico

---

## VIE 8 · "Museo de la Asistencia" — audioguía con tres vitrinas y una vacía
**Idea:** la pluma amarrada, la libreta y el recado en servilleta ya son piezas de museo; la última vitrina está apartada para la tuya.

**Por qué se comparte:** todos vieron una pluma amarrada con estambre. Se le manda a quien sigue pasando la libreta, como invitación y no como regaño.

**Guion** (una voz de audioguía)
Bienvenido al Museo de la Asistencia.
Pluma con estambre. La amarraron para que nadie se la llevara. Se llevaron la libreta.
Libreta, recuperada. Observe las firmas. Son nueve personas, y una sola letra.
Recado en servilleta. Dice: "Llegué a las ocho, luego le explico". Los expertos siguen esperando.
Última vitrina. Está vacía.
*(pausa)*
La apartamos para la libreta de su empresa.

**Escenas** (3D; cuatro pedestales, la cámara avanza despacio con cortes a detalle)
| Segundo | Se ve |
|---|---|
| 0–3 | De entrada, la pluma mordida con su estambre, iluminada como joya. Placa: "Pluma con estambre. Siglo XXI". |
| 3–10 | La cámara sigue el estambre hasta la punta: no hay nada amarrado del otro lado. |
| 10–17.5 | La libreta. Una luz recorre nueve firmas, todas con la misma letra y la misma tinta; se leen "Turno 1" a "Turno 9", sin nombres. |
| 17.5–26 | La servilleta, con mancha de café, en un marco dorado demasiado elegante. |
| 26–29.8 | La vitrina vacía con su luz prendida. Un segundo de silencio. |
| 29.8–33 | Acercamiento al cojín hundido, del tamaño de una libreta. |
| 33–36 | La placa final. Se apagan las otras luces. |

**Voz:** Dalia, muy formal y lenta (−4 a −6 %), con sonido de bocina chica y eco de sala. Es la audioguía la que hace gracia; ella nunca se ríe.
**Letra:** Jost, fina, solo en las placas. El subtítulo parece ficha de sala, abajo a la izquierda.
**Paleta:** grafito, blanco de galería y latón. Sin azul noche.
**Sonido:** pitido de audioguía al pasar de pieza, pasos en mármol y murmullo lejano.
**Cierre:** la placa vacía: "Donación de: ______. Recibimos libretas de lunes a sábado." Abajo, en letra de ficha: CheckONOFF.
**Foto real, si llega:** una mano real que deja una libreta gastada en la vitrina, segundos 30 a 33.

**Cuentas**
1. Tres piezas y una vitrina vacía = **cuatro** pedestales.
2. Nueve firmas en la hoja: deben poder contarse en pantalla.
3. No se dice que la libreta sea ilegal ni que todos deban cambiarla ya. El registro electrónico es obligatorio por tamaño: 251 o más trabajadores desde el 1 de mayo de 2027; 51 a 250 desde 2029; 11 a 50 desde 2030 (§13). La broma no cita la ley.

**Texto del post**
> Pieza favorita del museo: la pluma con estambre. Todos firmamos con una igual. 🖊️
>
> La libreta de asistencia tiene su encanto, hasta que llega el día de pago y hay que averiguar quién firmó por quién, si eso es un 7 o un 1 y dónde quedó la hoja del martes.
>
> No hace falta cambiar todo de golpe. Pasa una sola área durante una semana y compara contra la libreta. Lo que no coincida ya te dijo algo.
>
> CheckONOFF recibe las entradas por celular, por WhatsApp o por el checador que ya tienes. Para donar tu libreta al museo: +52 440 180 2213, WhatsApp.
>
> ¿Qué otra pieza falta en la colección?
>
> #ControlDeAsistencia

---

## 3. Tabla de variedad
| | Lun 4 | Mar 5 | Mié 6 | Jue 7 | Vie 8 |
|---|---|---|---|---|---|
| Tema | vacaciones, primer lunes | nómina e incidencias | cambios de turno | personal en campo | checar por otro, libreta |
| Formato | diálogo, perchero 3D | carta, noche en cámara fija y crayones | juego para adivinar, desde arriba | diálogo con lo ocurrido en imagen | recorrido con audioguía |
| Apertura | "Hoy somos tres" y cortina que sube | bota con carta | pregunta y llave | queja del cliente y portón cerrado | objeto absurdo como joya |
| Voz | dos, mismo cuarto | Dalia en confianza | Jorge merolico | dos, él más joven, risa | Dalia audioguía |
| Letra | Shrikhand y Rubik | Kalam | Bungee y Rubik | Atkinson Hyperlegible | Jost |
| Paleta | aguamarina y mantequilla | durazno y petróleo | rosa mexicano y limón | cal, menta y bugambilia | grafito y latón |
| Sonido | cortina y ganchos | cajita de música | peltre y güiro | calle sin timbre | pitido y mármol |
| Duración | ~42 s | ~42 s | ~34 s | ~40 s | ~36 s |
| Cierre | falta otro mandil | los Reyes checaron | etiqueta por llenar | "Los dos decían la verdad" | placa de donación |
| WhatsApp en el post | ver tu calendario | platícanos cómo le haces | mándanos tus turnos | cuántos visitan clientes | donar tu libreta |

**Contra la semana 53:** ninguna letra se repite (Inter, Nanum Pen, Marcellus, Barlow Condensed, Libre Caslon y Liberation Mono quedan fuera), ni las paletas ni los cierres. Los dos diálogos se apartan de la llamada: son de día, en persona, sin calculadora ni horas extra. En el lunes habla primero ella.
**Riesgo de parecido:** el martes pasa de noche y lleva papel, como la llamada y el plumón. Lo separan el crayón, la bota y la luz que cambia; si en pruebas se ve ámbar u oscuro, se aclara la noche.

## 4. Lo que tiré o cambié
- **La rosca y el muñeco:** la tiré. Era la misma mecánica de las uvas del 31 (comida de temporada que explica una regla) y habría puesto dos de Reyes seguidas.
- **Lotería de la nómina:** divertida, pero repetía el tema del martes y eran casi puras tarjetas con texto. Queda en reserva.
- **Reyes con globo:** cambié el globo por la bota. Soltar globos ensucia, y la bota de trabajo dice mejor quién escribe.
- **El lunes abría con "¿Cinco de vacaciones?":** era el mismo arranque que "¿Sesenta horas extra?". Ahora abre ella con "Hoy somos tres".
- **Vasos con final vacío:** era trampa. Ahora la llave se puede seguir y el chiste es que el ganador no sabe que ganó.
- **Técnico contra cliente mentiroso:** había un villano. Con el timbre descompuesto nadie queda mal.
- **Vitrina de la semana de 48 horas:** la quité del museo. No era un objeto y desviaba hacia otro tema.
- **"La cara de nómina" y persona a cámara:** siguen siendo buenas, pero necesitan a una persona real. Pendientes hasta que haya foto o alguien grabe.

**Punto más débil de cada uno:** lunes, depende de que las dos voces suenen a plática; martes, si se lee parejo suena a poema; miércoles, falla si no se puede seguir la llave; jueves, el perro 3D puede verse de juguete; viernes, es el más lento y el que puede perder gente en el segundo 10.

## 5. Qué producir primero
1. **Lunes 4, "Somos tres".** Vence primero, es la segunda prueba del diálogo y sale con objetos simples.
2. **Martes 5, "Queridos Reyes Magos".** Tiene fecha fija: después del 6 ya no sirve.
3. **Miércoles 6, los vasitos.** Pocos objetos; lo delicado es la continuidad.
4. **Viernes 8, el museo.** Cuatro objetos y casi nada de animación. Se adelanta para dejarle tiempo al jueves.
5. **Jueves 7, "Con suéter".** El más laborioso, por el perro y la planta. **Si el perro no convence,** se ve solo su sombra, el hocico y el suéter tejido de cerca.

**Antes de Blender:** subir los textos de voz de lunes y jueves y escucharlos completos. Si el diálogo no suena natural, se corrige el guion antes de dibujar. Si no quedan bien los cinco, se publican los que sí.

## 6. Cómo saber si funcionó (escrito antes de publicar)
- Se mide a las 48 h, en Instagram. La retención solo cuenta con alcance de 10 o más.
- **Diálogo:** la pista sigue viva si lunes **y** jueves pasan de 10 s de vista promedio y al menos uno llega a 100 de alcance. Si ninguno llega a 100, la llamada pudo ser un caso aislado. Con tres videos tampoco se declara regla.
- **Miércoles:** la señal es que alguien ajeno comente su respuesta o que la vista promedio pase de 18 s, cuando empieza la pregunta.
- **Martes y viernes:** al menos un compartido o comentario ajeno entre los dos.
- El lunes compite también con el regreso de vacaciones, y el martes con la noche de Reyes: la fecha puede pesar tanto como el formato.
