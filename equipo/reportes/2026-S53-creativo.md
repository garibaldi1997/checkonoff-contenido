**DIRECCIÓN CREATIVA · CheckONOFF, semana 53.** Vi los 5 reels de la semana, 3 anteriores (25/11, 24/12, 25/12), los guiones, el motor y las métricas de ESTRATEGIA.md. No edité el repo. Nada está producido ni probado; las duraciones son estimaciones por conteo de palabras.

## 1. Por qué se ven iguales y de bot
Pegué los 5 primeros cuadros y los 5 últimos. Los últimos son **la misma lámina cinco veces**; los primeros, la misma plantilla con otro color de fondo.
- **El dueño tiene razón también en lo de personas reales:** ningún reel de la semana trae una (`gente()` no se usa en ninguno y `gente/` está vacía), aunque nuestra propia regla lo exige.
- **Tipografía:** Nunito 900 en todo, centrada, con una palabra de color. Título siempre arriba (y≈300), objeto en medio, subtítulo en cajita a y=1284 y el tercio de abajo vacío.
- **Muñecos:** la misma cápsula sin manos, con la misma sonrisa ante una pérdida de $7,500 y brazos arriba al final. Parecen fichas de juego, no gente que trabaja.
- **Color como semáforo:** claro = problema, azul = explicación, rojo = dinero, verde = nosotros. Cuando sale el verde, el público ya sabe que viene el anuncio.
- **Cierre:** `cierre.js` trae fijos logo, "Escríbenos", "GUÍA" y teléfono. 43 de 109 guiones terminan con esa misma frase.
- **Guion:** 5 de 5 siguen el molde afirmación + contradicción + "¿Cómo?/¿Por qué?", luego una cuenta, una falsa sorpresa ("Y eso no es lo peor", "Y aquí viene lo delicado"), "CheckONOFF te muestra…" y GUÍA. Pregunta y respuesta del mismo narrador, frases de 4 a 8 palabras. Nadie habla así.
- **Ritmo:** 36 a 42 s todos, algo nuevo cada 2.5 s, sin un silencio ni un plano que respire.
- **Sonido:** `sonido.py` genera la misma pista para todos: 112 bpm, los mismos 4 acordes, el mismo golpe y "ding" en el cierre.
- **Tarjeta de producto:** la misma tabla blanca con Ana, Luis, Karla y Jorge; aparece en los 5.
- **La raíz son nuestras reglas:** "guion de 8 piezas obligatorio", "todos con v3", "una clave de color por título". Mientras sigan obligatorias, saldrán otros cinco iguales. Propongo dejar fijos solo los datos, la legibilidad y la zona visible.
- **Dato a favor (muestras chicas):** retuvieron más las escenas concretas, el chat y los diálogos con cifra al inicio (10 a 16 s). En la semana 52, 4 de 5 reels retuvieron menos de 3 s.

## 2. Cinco conceptos
Las fotos de la biblioteca `hq/` y `photos/` ya están registradas como usadas; hay que conseguir nuevas. En ficción, evitar caras de frente: usar manos, nuca o perfil, para no colgarle a un modelo una conducta. WhatsApp va en el texto del post, no en el video.

### LUN 28 · "Si nadie se quedó" — llamada telefónica (foto a sangre, 2 voces, sin 3D, ~34 s)
**Idea:** el dueño de un negocio le reclama a nómina 60 horas extra y se va quedando sin argumentos.
**Guion** (J = Jorge, dueño del negocio; D = Dalia, nómina):
J: ¿Sesenta horas extra? Si nadie se quedó. / D: Por eso le marqué. / J: A ver, explíqueme. / D: Son treinta, del turno de día. Ocho horas, de lunes a sábado. / J: Cuarenta y ocho. Como siempre. / D: Ajá. Nomás que el viernes el máximo baja a cuarenta y seis. / J: ¿Y? / D: Y nos sobran dos por persona. / J: *(pausa de 1.2 s)* Sesenta. / D: Cada semana. / J: ¿Y eso en dinero? / D: Si ganan quinientos diarios, la hora doble sale en ciento veinticinco. Son siete mil quinientos. / J: ¿Al mes? / D: A la semana. / J: No, pues muévale al horario. / D: ¿Antes del lunes cuatro? / J: Ya. *(cuelga)*
**Escenas:** 0–3 mujer de perfil con teléfono, oficina casi vacía; el texto "¿60 horas extra?" ya está puesto · 3–12 la foto no cambia, acercamiento de 6 %; lo que dice él entra por la izquierda y lo de ella por la derecha · 12–17 se apunta a mano sobre la foto: 30 × 2; en la pausa solo se oye la línea · 17–27 corte a manos con calculadora: 30 × 2 × $125 · 27–31 regreso a la primera foto con $7,500 pequeño, no gigante · 31–34 cierre.
**Paleta:** ámbar de lámpara, azul noche, blanco hueso; nada de verde. **Tipografía:** Inter Medium 54 px para el diálogo, alineada a los lados; Caveat para la cuenta.
**Sonido:** voz de él filtrada como teléfono (300–3400 Hz), ventilador, teclas. Sin música.
**Cierre:** "Llamada finalizada · 00:34". Debajo: "¿Cuántos tienes tú de 48? Multiplícalos por 2." Logo de 60 px en la esquina. Al inicio, "Escena ficticia" en pequeño.
**Sin foto:** pantalla de llamada oscura de diseño propio, dos ondas de voz y una libreta donde se escribe la cuenta.
**Se comparte porque** el de nómina se lo manda a su jefe: es la llamada que no sabe cómo empezar.

### MAR 29 · "Gerentes" — chat en tiempo real (SIN VOZ, sin 3D, ~28 s)
**Idea:** dos sucursales cuentan horas "a su manera" y lo confiesan solitas en el grupo.
**Guion en pantalla** (N = Nómina, C = Centro, No = Norte):
N: Oigan, Centro trae 6 horas extra y Norte 0 / N: mismo puesto, mismo horario / N: quién está mal? / C: yo no / No: yo tampoco / N: cómo las cuentan? / C: las apunto en mi libreta / C: [foto: "vie 2 h, creo"] / N: ahí dice "creo" / C: es que el viernes estuvo pesado / N: y en Norte? / No: en el excel, los viernes / N: de toda la semana?? / No: tengo buena memoria / No: [HORAS_FINAL_v7.xlsx] / N: *escribiendo… se detiene… escribiendo…* / N: o sea que no sé si voy a pagar de más o de menos / No: pues saca el promedio, no? / *Nómina cambió el nombre del grupo a "Desde el lunes todos checan igual"*
**Escenas:** 0–3 las dos primeras burbujas ya están; entra "quién está mal?" · 3–6 "yo no / yo tampoco", pegados · 6–13 libreta; toque para ampliar "creo" · 13–19 Excel y "buena memoria" · 19–22 solo "escribiendo…" (la pausa es el chiste) · 22–25 "saca el promedio" · 25–28 cambia el nombre del grupo.
**Paleta:** crema, lila pálido y vino en las burbujas. Interfaz propia, sin logotipo ni verde de WhatsApp. **Tipografía:** Inter Regular 40 px como mínimo; Kalam solo en la libreta.
**Sonido:** teclado, aviso de mensaje y vibración sobre mesa. Se entiende en mudo.
**Cierre:** el chat se queda quieto; una línea gris abajo: "CheckONOFF: la misma regla en todas las sucursales". Arriba, "Chat ficticio".
**Sin foto:** funciona igual; la libreta se dibuja en HTML.
**Se comparte porque** todos conocen a alguien que propondría sacar el promedio.

### MIÉ 30 · "Siete diez" — falso documental de naturaleza (personas reales, Jorge lento −8 %, ~38 s con pausas)
**Idea:** la cámara observa cómo un retardo se vuelve costumbre. La burla es para la empresa que no lo ve, no para el trabajador.
**Guion:** Siete diez. Entra el primero. Camina sin prisa. Saluda. Nadie le dice nada. Los demás toman nota. *(silencio)* Al día siguiente, ya son cuatro. Uno trae café. Una semana después, los veinte llegan a las siete diez. Muy puntuales. *(silencio)* Diez minutos, veinte personas. Más de tres horas diarias. En veinte días de trabajo: sesenta y seis horas. El jefe busca en la nómina. Ahí no sale nada. *(silencio)* Y así, sin que nadie lo decidiera, las siete diez se volvieron las siete.
**Escenas:** 0–4 pasillo de planta con una persona de espaldas; rótulo "7:10 a. m. · así se van 66 horas al mes" · 4–10 tres detalles de la misma foto: zapatos, mochila, compañeros que voltean · 10–18 la misma puerta con 4 recortes y luego 20 siluetas en grupo · 18–27 datos como fichas de campo: "Ejemplares: 20 · Retraso: 10 min · Pérdida: 66 h/mes" · 27–32 manos revisando un recibo · 32–38 reloj de pared: el rótulo "7:10" se borra y queda "7:00" con las manecillas en 7:10.
**Paleta:** verde olivo, ocre y gris, foto desaturada con grano; ni rojo ni verde de marca. **Tipografía:** Playfair, abajo a la izquierda; fichas en JetBrains Mono.
**Sonido:** pájaros, grillos y viento sintetizados; al final, la chicharra de entrada. Subtítulo blanco sin caja.
**Cierre:** "¿A qué hora son tus siete?" y en pequeño "CheckONOFF · ves el primer retardo el mismo día". Al inicio, "Falso documental".
**Sin foto:** siluetas a contraluz tras un vidrio esmerilado con la puerta abriéndose.
**Se comparte porque** "a qué hora son tus siete" se presta para etiquetar a alguien.

### JUE 31 · "Cuarenta y ocho uvas" — plano secuencia 3D (Dalia tranquila +0 %, ~28 s)
**Idea:** la reforma contada con las uvas de Año Nuevo, sin un solo corte. Es el único 3D de la semana.
**Guion:** Cuarenta y ocho uvas. Una por cada hora de la semana, en el turno de día. *(campanada)* Mañana se van dos. En el veintiocho, otras dos. Otras dos. Y otras dos. Dos mil treinta: cuarenta. Tampoco se ve tan grave, ¿no? *(pausa)* Bueno. Ahora sienta a diez personas. *(la cámara sube)* Son ochenta uvas menos. Cada semana. O consigues a dos personas más, o acomodas mejor los turnos. Tienes tres años. Provecho.
**Escenas (una toma):** 0–5 plato desde arriba, 48 uvas ordenadas de 8 en 8, tarjeta "48 h" · 5–13 cuatro campanadas; en cada una ruedan 2 uvas y la tarjeta cambia a 46, 44, 42, 40 con su año · 13–15 quietud sobre el plato casi igual · 15–21 la cámara sube: mesa para diez; las 80 uvas ruedan al centro · 21–25 el montón de 80 queda junto a dos sillas vacías · 25–28 se apaga una vela.
**Paleta:** mantel vino, luz de vela, uva verde natural, dorado apagado. **Tipografía:** casi nada en pantalla; tarjetas de mesa en Playfair cursiva; subtítulo pequeño abajo.
**Sonido:** campana grave, uvas rodando sobre loza, murmullo lejano. Sin música.
**Cierre:** la última tarjeta dice "2030 llega en tres años. Feliz año." y el logo va bordado en la servilleta, sin voz ni teléfono.
**Personas:** opcional, recorte de una mano real tomando las 2 primeras uvas; sin foto, ruedan solas. Sin muñecos: sillas.
**Se comparte porque** es de esa noche y explica en segundos lo que nadie quiere leer en fiestas.

### VIE 1 · "El plumón" — papel y mano real (Jorge rápido +10 %, pensando en voz alta, ~20 s)
**Idea:** un supervisor corrige el horario pegado en la pared. El video termina siendo la hoja que necesitas.
**Guion:** Cuarenta y ocho, ya no. Cuarenta y seis. A ver. De lunes a viernes, ocho. Eso se queda. El sábado… seis. Cuarenta y seis. Ya quedó. ¿El sueldo? Igual. Ese no se baja. ¿Y si no le muevo? Dos horas extra por persona, y dobles. *(pausa)* No, gracias. Listo. A pegarlo.
**Escenas:** 0–2 hoja impresa "TURNO DE DÍA · L a S · 8 h · 48 h" con el 48 ya tachado (se entiende sin sonido) · 2–5 el plumón escribe 46 · 5–10 palomitas de lunes a viernes; en sábado tacha 8 y pone 6 · 10–13 encierra "Sueldo: igual" · 13–16 al margen escribe "+2 h dobles" y lo raya · 16–17 cinta en las esquinas · 17–20 hoja final fija.
**Paleta:** papel, corcho, plumón azul y rojo. **Tipografía:** Liberation Mono en la hoja, Caveat en lo escrito. **Movimiento:** 12 cuadros por segundo, a saltos, como cuadro por cuadro.
**Sonido:** plumón que rechina, cinta, radio lejana. Sin música ni subtítulo aparte: la hoja lleva el texto.
**Cierre:** "Tómale captura", 3 s con la hoja limpia: L a V 8 h, sábado 6 h, 46 h, mismo sueldo. Logo como sello de tinta en la esquina.
**Sin foto:** plumón dibujado con sombra, sin mano. **Se comparte porque** se manda como captura al grupo de encargados.

### Producción
- `render.py` espera una sola voz: para el lunes hay que unir los audios y tiempos de cada línea; para el martes, pista muda y `[]` como palabras (y no llamar `subtitulos`).
- No importar `cierre.js`. Cada reel lleva su propio sonido, no la base de 112 bpm.
- **Orden sugerido:** lunes, martes y viernes primero (no llevan 3D). Mover el miércoles si no hay buenas fotos: es el que más pierde sin ellas.
- Teléfono y GUÍA siguen en el texto del post. En video, como máximo un llamado directo cada dos semanas y con otra redacción. Riesgo: pueden bajar los contactos; comparar WhatsApp nuevos, además de la retención.
- **Regla antirrepetición:** entre dos reels seguidos deben cambiar al menos 5 de 7: formato, tipografía, paleta, colocación del texto, sonido, duración, cierre.

## 3. Diez formas de hablar prohibidas
| Suena a bot | Mejor |
|---|---|
| 1. "¿Cómo? / ¿Por qué?" tras cada dato | Que pregunte otro personaje, o dar el dato y callarse |
| 2. "Y eso no es lo peor" / "Aquí viene lo delicado" | Decir lo peor de una vez |
| 3. "Haz la cuenta conmigo" | "Son veinte. Diez minutos cada uno." |
| 4. "Lo que no se mide, no se corrige" | "En la nómina no sale nada" |
| 5. "¿La salida?" / "¿La solución?" | "Pues muévale al horario" |
| 6. "CheckONOFF te muestra…" siempre en el penúltimo renglón | Que se vea en la escena, o una línea escrita al final |
| 7. "Escríbenos GUÍA al WhatsApp" | Cierre según la historia: "Tómale captura", "¿A qué hora son tus siete?" |
| 8. Tríos perfectos: "Mismo puesto. Mismo horario. Mismo sueldo." | Una frase normal: "Hacen lo mismo y salen a la misma hora" |
| 9. "Puede que las dos estén mal. Porque nadie midió." (sentencia de narrador) | Que alguien se delate: "ahí dice 'creo'" |
| 10. "Tu empresa genera…", "optimiza", "de manera eficiente" | "Te salen…", "te ahorras la vuelta", "ya no lo pasas a mano" |

**Prueba final:** leerlo en voz alta. Si no se lo dirías así a un compañero en el pasillo, se reescribe.
