**ALGORITMOS Y DISTRIBUCIÓN, 28/12/2026**
Límite: la red de esta sesión bloqueó abrir las páginas. Todo sale de extractos del buscador, no de lectura completa, incluso en fuentes oficiales. Confianza: A = extracto de fuente oficial; M = prensa que cita a la plataforma, o estudio con datos; B = opinión o dato en conflicto.

**1. CONFIRMADO O DECLARADO POR LA PLATAFORMA**
Instagram
- [M] Señales según Mosseri (ene 2025): tiempo de visualización, likes por alcance y envíos por alcance. El tiempo pesa más; para no seguidores, los envíos por DM pesan más que los likes. No hallé una declaración suya más reciente. [SMT](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-for-2025/738034/)
- [A] Un reel se muestra primero a un grupo pequeño de no seguidores. [IG](https://creators.instagram.com/blog/helping-creators-of-all-sizes-break-through)
- [A] Para ser recomendable: 3 min o menos. Pierden recomendación los que tienen marca de agua, baja resolución, bordes, están en silencio **o son mayormente texto**. Parte de esta guía es antigua. [IG](https://creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators), [Ayuda](https://help.instagram.com/1525585517644948/)
- [A] Trial reels: cuenta profesional pública con **200 seguidores o más** (personal: 1,000). Con 2 no podemos usarlos. [Ayuda](https://help.instagram.com/1013292530224018) La API ya los admite (`trial_params`). [Meta](https://developers.facebook.com/docs/instagram-platform/changelog)
- [M] IA (2/12/2026): imagen, video o audio realista hecho con IA y sin etiqueta deja de recomendarse; si se reincide, puede caer todo el perfil. Etiquetar no baja el alcance, según Instagram. Caricatura y retoques menores no la requieren. [TechCrunch](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/), [Metricool](https://metricool.com/instagrams-new-ai-label/) La ayuda oficial ya pedía etiqueta en video fotorrealista y **audio que suena real**. [Ayuda](https://help.instagram.com/761121959519495) Por API: `is_ai_generated`. [Meta](https://developers.facebook.com/documentation/instagram-platform/content-publishing)
- [M] Originalidad (30/4/2026): las cuentas que sobre todo resuben contenido ajeno pierden recomendaciones, también en fotos y carruseles. [IG](https://creators.instagram.com/blog/rewarding-original-creators-on-instagram) No hallé regla que castigue repetir una plantilla propia.
- [M] Máximo 5 hashtags (dic 2025); ayudan a la búsqueda, no al alcance. [SMT](https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/) [A] La búsqueda empata texto: palabras clave en el caption, no en comentarios. [IG](https://creators.instagram.com/blog/tips-for-improving-your-reach)
- [A] Audio de la biblioteca de Instagram u original: rasgo de reels recomendados. Collab lleva el post a ambas audiencias; la API acepta hasta 3 colaboradores y portada propia. [Meta](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)

LinkedIn
- [A] Reduce publicaciones repetitivas o de poca sustancia, el "comenta SÍ" y videos que no corresponden al texto. Los comentarios automatizados pueden salir de "Más relevantes" y no verse fuera de la red de quien comenta. [LinkedIn](https://news.linkedin.com/2026/ImprovingTheFeed)
- [A] "AI slop" = pulido pero sin punto de vista; dice haber bajado 40% sus vistas. [LinkedIn](https://news.linkedin.com/2026/how-linkedin-is-tackling-ai-slop)
- [A] Usa tiempo de permanencia (dwell) desde 2020. [Ingeniería](https://engineering.linkedin.com/blog/2020/understanding-feed-dwell-time)

Facebook
- [A] Los Reels se ordenan prediciendo si la persona verá, dará like o compartirá. [Meta](https://transparency.meta.com/features/explaining-ranking/fb-reels/)
- [M] Unir clips, narrar lo que ya se ve o cambios menores (bordes, subtítulos, velocidad) sobre material ajeno sin aportar cuenta como no original. [Meta](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/)

**2. ESTUDIOS CON DATOS (correlación, no causa)**
- [M] Duración: mayor tasa de alcance entre 30 y 60 s. En cuentas de 1,000 a 5,000 seguidores: reel 9.78%, carrusel 8.80%, imagen 7%. No cubre cuentas de casi cero. [Socialinsider](https://socialinsider.io/blog/instagram-reels-statistics/)
- [M] Perfil vs página en LinkedIn (673,658 posts): interacción 63% mayor en perfiles, con impresiones promedio similares. En páginas ganan carruseles, multiimagen y encuestas; el video rinde menos. [Metricool](https://metricool.com/press-release-linkedin-study-2026/)
- [M] Responder comentarios se asocia con más interacción: LinkedIn 30%, Instagram 21%, Facebook 9%. [Buffer](https://buffer.com/resources/replying-to-comments-boosts-engagement/)
- [M] Frecuencia: LinkedIn, 2 a 5 por semana. [Buffer](https://buffer.com/resources/how-often-to-post-on-linkedin/) Instagram: publicar más se asocia con crecer más. [Buffer](https://buffer.com/resources/how-often-to-post-on-instagram/)

**3. OPINIÓN O CONFLICTO [B]**: "los envíos valen 3 a 5 veces un like" (sin fuente oficial). Mejor hora: [Buffer](https://buffer.com/resources/when-is-the-best-time-to-post-on-instagram) y Sprout no coinciden. Enlaces en LinkedIn: un análisis los ve bajar en perfiles (-27% impresiones) y subir en páginas (+51%). Portada: sin dato sólido de que mueva alcance.

**4. OCHO DECISIONES, por impacto esperado (juicio mío)**
1. **El perfil del fundador es el canal principal en LinkedIn**: 2 a 3 piezas por semana con su voz (humor laboral, anécdota, opinión); la página acompaña. *Solo persona*: anécdota real, visto bueno y respuestas.
2. **Etiquetar ya la IA realista**: revisar reels publicados y próximos con personas, escenas o **voz** sintética realista y activar `is_ai_generated`. Lo grave es no etiquetar.
3. **DEJAR la plantilla única**: mismo cierre "Escríbenos", gancho, música, color y ritmo. No hay castigo confirmado en IG por plantilla propia; LinkedIn sí reduce lo repetitivo. Rotar 4 o 5 estructuras; CTA a WhatsApp en 1 de cada 4 o 5 piezas, y en las demás ninguno o uno propio del tema.
4. **Diseñar para que se mande por DM**: "esto es para tu jefe / la de nómina". Un solo conflicto reconocible, entrando directo a la escena, sin logo inicial. Medir envíos por alcance y tiempo promedio, no likes.
5. **Personas reales y pantalla real; DEJAR los reels que son casi puro texto.** *Solo persona*: grabar con celular al fundador, clientes o un checador real, 1 sesión por quincena.
6. **Llegar a 200 seguidores en Instagram** para abrir trial reels: invitar a clientes, equipo y contactos, y 1 collab al mes con contador, despacho de nómina o cliente. *Solo persona*: conseguir y aceptar la collab. DEJAR de planear trial reels por ahora; no comprar seguidores.
7. **Adaptar por red, no clonar**: IG, reel de 30 a 60 s como punto de partida (más corto si la idea lo pide). LinkedIn página: priorizar los carruseles y bajar el reel diario a 1 o 2 por semana. Facebook: solo los mejores reels, sin marca de agua. Mantener el diario en IG solo si cada pieza es distinta; si no, 4 o 5 buenas.
8. **Texto para búsqueda y conversación**: frase real ("control de asistencia", "retardos", "horas extra") dicha, en pantalla y en la primera línea del caption; 0 a 3 hashtags específicos y cambiantes, DEJAR el bloque fijo. Contestar todo comentario, idealmente el mismo día. *Solo persona*: comentar en posts ajenos y responder con criterio; no automatizar comentarios.

**Hora**: no perseguir "la mejor"; alternar 2 franjas por 4 semanas y decidir con datos propios. Con tan poco volumen, juzgar por grupos de 8 a 10 piezas, no por un reel.
**Por verificar**: a mano, el texto íntegro de la regla de IA y las 3 últimas publicaciones; el meme de 10,015 impresiones es un solo caso: probar 4 o 5 variantes antes de llamarlo fórmula.
