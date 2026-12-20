// Marca personal v2 (referencias que pidió Garibaldi): una sola imagen de alto impacto
// · mito con foto · humor laboral · infografía de lista · infografía comparativa · frase · reto.
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs'), path = require('path');
const { CSS } = require('../plantillas/premium_base');
const D = __dirname;
const b64 = (f, m) => `data:${m};base64,` + fs.readFileSync(path.join(D, f)).toString('base64');
const AV = b64('avatar.png', 'image/png');
const F = n => b64(`fotos/${n}.jpg`, 'image/jpeg');
const SERIF = `@font-face{font-family:PF;font-weight:700;src:url(${b64('playfair_700.woff2', 'font/woff2')})}`;
const K = { bg: '#0F1E36', bg2: '#16294A', t: '#2EC4B6', o: '#F5B841', r: '#FF5A5F', s: '#B8C4D6' };
const MCSS = `${CSS}${SERIF}
.f{background:${K.bg};color:#fff}
.firma{position:absolute;left:60px;right:60px;bottom:44px;display:flex;align-items:center;gap:18px;font-size:24px;color:${K.s};z-index:9}
.firma img{width:68px;height:68px;border-radius:50%;border:3px solid ${K.t}}
.firma b{color:#fff;font-size:26px;display:block}
.up{text-transform:uppercase;font-weight:800;letter-spacing:-.01em;line-height:1.02}
.ac{color:${K.t}}.or{color:${K.o}}.rd{color:${K.r}}`;
const firma = (claro) => `<div class="firma" style="${claro ? `color:#4a5670` : ''}"><img src="${AV}"><div><b style="${claro ? 'color:#0F1E36' : ''}">Dr. Garibaldi Corona</b>Médico laboral · Fundador de CheckONOFF y Dieloxia</div></div>`;
const P = {};

// 1 · Mito con foto
P.mito_postura = `<img src="${F('escritorio')}" style="position:absolute;left:0;top:-60px;width:1080px">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,30,54,0) 35%,rgba(15,30,54,.85) 60%,${K.bg} 78%)"></div>
<div style="position:absolute;left:60px;top:56px;background:${K.r};color:#fff;font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">MITO DE OFICINA</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:820px;font-size:70px;text-align:center">La <span class="ac">“postura perfecta”</span> no existe: tu espalda necesita que te <span class="or">muevas.</span></div>
${firma()}`;

// 2 · Humor laboral
P.humor_registro = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:44px;font-weight:600;line-height:1.38">
— Jefe: ¿Te puedes quedar un ratito más?<br>— Yo: Claro, ¿lo apunto como hora extra?<br>— Jefe: Mejor no lo apuntes.<br>— El registro electrónico obligatorio en 2027:</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden">
 <img src="${F('escepticismo')}" style="position:absolute;left:0;top:-170px;width:960px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:66px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">Ya lo apunté yo. 👀</div></div>
${firma(true)}`;

// 2b · Humor laboral (serie "Jueves de realidad con humor": el formato con más alcance en LinkedIn, 10,015 impresiones)
P.humor_horas_extra = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:44px;font-weight:600;line-height:1.38">
— RRHH: ¿Quién autorizó 14 horas extra?<br>— Supervisor: Nadie, se fueron juntando solitas.<br>— RRHH: ¿Y el tope no era de 9?<br>— La nómina del jueves:</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden">
 <img src="${F('sorpresa')}" style="position:absolute;left:0;top:-180px;width:960px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:66px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">¿Las triples también? 😳</div></div>
${firma(true)}`;

// 3 · Infografía de lista
const senales = [['😴', 'Cansancio que no se quita', 'ni después del fin de semana'], ['📅', 'Más faltas y retardos', 'sin motivo claro'], ['⚠️', 'Errores en lo que ya dominaban', 'tareas de siempre, mal hechas'], ['😤', 'Irritabilidad', 'discusiones por cosas pequeñas'], ['🔇', 'Silencio en las juntas', 'nadie propone nada'], ['🪑', 'Presentismo', 'están, pero no rinden'], ['🚪', 'Hablan de irse', 'o actualizan su CV en horario']];
P.info_burnout = `<div style="position:absolute;inset:0;background:#F4F6FA"></div>
<div class="up" style="position:absolute;left:60px;right:60px;top:54px;color:${K.bg};font-size:64px;text-align:center">7 señales de que tu equipo está <span class="rd">agotado</span></div>
<div style="position:absolute;left:60px;right:60px;top:210px;text-align:center;font-size:32px;font-weight:600;color:#4a5670">(y no te lo va a decir)</div>
<div style="position:absolute;left:60px;right:60px;top:290px;display:grid;grid-template-columns:1fr 1fr;gap:18px">
${senales.map(([e, t, d], i) => `<div style="background:#fff;border-radius:24px;padding:22px 24px;display:flex;gap:18px;align-items:center;box-shadow:0 8px 20px rgba(15,30,54,.08);${i === 6 ? 'grid-column:1/3' : ''}">
 <div style="width:78px;height:78px;border-radius:50%;background:${K.bg};display:grid;place-items:center;font-size:40px;flex-shrink:0">${e}</div>
 <div><div style="font-size:21px;font-weight:800;color:${K.t}">${i + 1}</div><div style="font-size:30px;font-weight:800;color:${K.bg};line-height:1.1">${t}</div><div style="font-size:23px;color:#5b667a;margin-top:4px">${d}</div></div></div>`).join('')}</div>
<div style="position:absolute;left:60px;right:60px;top:1150px;text-align:center;font-size:22px;color:#6b7690">Basado en mi práctica como médico laboral y en la NOM-035-STPS-2018 (factores de riesgo psicosocial)</div>
${firma(true)}`;

// 4 · Infografía comparativa
const malo = [['⏱️', 'Horas extra que nadie autorizó', 'y que igual se pagan'], ['⚖️', 'Demandas sin prueba', 'ante la autoridad, la ley presume lo que diga el trabajador'], ['🥱', 'Fatiga y accidentes', 'jornadas largas que nadie ve'], ['🧾', 'Nómina con errores', 'capturas a mano cada quincena']];
const bueno = [['✅', 'Pagas lo justo', 'ni más ni menos'], ['📂', 'Tienes la prueba', 'registro de cada entrada y salida'], ['💚', 'Turnos sanos', 'descansos y límites que se cumplen'], ['⚡', 'Quincena en minutos', 'la pre-nómina sale sola']];
const col = (items, c, x) => `<div style="position:absolute;left:${x}px;width:450px;top:580px;display:flex;flex-direction:column;gap:46px">${items.map(([e, t, d]) => `<div style="display:flex;gap:18px;align-items:flex-start">
 <div style="width:64px;height:64px;border-radius:50%;border:3px solid ${c};display:grid;place-items:center;font-size:30px;flex-shrink:0">${e}</div>
 <div><div style="font-size:33px;font-weight:800;line-height:1.1">${t}</div><div style="font-size:25px;color:${K.s};margin-top:6px;line-height:1.25">${d}</div></div></div>`).join('')}</div>`;
P.info_costo = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:60px;text-align:center">El costo oculto de<br><span class="or" style="font-size:84px">no medir la jornada</span></div>
<div style="position:absolute;left:60px;right:60px;top:330px;text-align:center;font-size:30px;color:${K.s};line-height:1.35">No siempre el problema es la gente:<br>a veces es lo que nadie mide.</div>
<div style="position:absolute;left:180px;right:180px;top:440px;height:3px;background:${K.o}"></div>
<div class="up" style="position:absolute;left:60px;top:480px;font-size:34px" ><span class="rd">✕ Sin registro</span></div>
<div class="up" style="position:absolute;left:570px;top:480px;font-size:34px"><span class="ac">✓ Con registro</span></div>
${col(malo, K.r, 60)}${col(bueno, K.t, 570)}
<div style="position:absolute;left:540px;top:490px;width:2px;height:640px;background:rgba(255,255,255,.15)"></div>
${firma()}`;

// 5 · Frase
P.frase_salud = `<img src="${F('agave')}" style="position:absolute;left:0;top:-200px;width:1080px">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,250,240,.95) 0%,rgba(255,250,240,.88) 48%,rgba(255,250,240,0) 70%)"></div>
<div style="position:absolute;left:70px;right:70px;top:110px;text-align:center;font-family:PF,serif;font-weight:700;font-size:74px;line-height:1.12;color:#0F1E36">Una empresa sana no es la que no tiene problemas, sino la que los detecta a tiempo.</div>
<div style="position:absolute;left:0;right:0;top:620px;text-align:center;font-size:30px;font-weight:700;letter-spacing:.12em;color:#0F1E36">— DR. GARIBALDI CORONA</div>
${firma()}`;

// 6 · Reto pausa activa
const ej = [['🙆', 'Cuello', 'Oreja al hombro, 15 s por lado'], ['🔄', 'Hombros', '10 círculos lentos hacia atrás'], ['✋', 'Muñecas', 'Palma al frente, jala suave 15 s'], ['🚶', 'Camina', '1 minuto o sube un piso']];
P.info_pausa = `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 80% 50% at 50% 0%,#1d3a66,${K.bg})"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.o};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">RETO · 2 MINUTOS</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:150px;font-size:84px">Pausa activa<br><span class="ac">conmigo</span></div>
<div style="position:absolute;left:60px;right:60px;top:420px;display:grid;grid-template-columns:1fr 1fr;gap:22px">${ej.map(([e, t, d], i) => `<div style="background:${K.bg2};border:2px solid rgba(255,255,255,.08);border-radius:28px;padding:30px;height:300px">
 <div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:90px">${e}</span><span style="font-size:60px;font-weight:800;color:${K.t}">${i + 1}</span></div>
 <div style="font-size:44px;font-weight:800;margin-top:18px">${t}</div><div style="font-size:28px;color:${K.s};margin-top:8px;line-height:1.3">${d}</div></div>`).join('')}</div>
<div style="position:absolute;left:60px;right:60px;top:1100px;text-align:center;font-size:22px;color:${K.s}">Si sientes dolor, detente. No sustituye una valoración médica.</div>
${firma()}`;

// ═════ Semana 2–6 nov 2026 ═════
// Adivina el dato (lunes)
const opc = (l, t, x) => `<div style="position:absolute;left:${x}px;width:300px;top:700px;height:300px;border-radius:30px;background:${K.bg2};border:3px solid rgba(255,255,255,.12);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px"><div style="width:76px;height:76px;border-radius:50%;background:${K.o};color:${K.bg};font-size:44px;font-weight:800;display:grid;place-items:center">${l}</div><div style="font-size:44px;font-weight:800;text-align:center;line-height:1.1">${t}</div></div>`;
P.dato_triples = `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 0%,#1d3a66,${K.bg})"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.o};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">ADIVINA EL DATO</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:68px">¿Cuántas horas extra <span class="or">triples</span> se pueden pagar a la semana desde la reforma?</div>
${opc('A', '0 horas', 60)}${opc('B', '4 horas', 390)}${opc('C', 'Sin límite', 720)}
<div style="position:absolute;left:60px;right:60px;top:1080px;text-align:center;font-size:34px;font-weight:700;color:${K.t}">Responde con A, B o C 👇 · la respuesta va al final del post</div>
${firma()}`;
// Mito sin foto (martes)
P.mito_nom035 = `<div style="position:absolute;inset:0;background:${K.bg}"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.r};color:#fff;font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">MITO DE RRHH</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:78px;text-decoration:line-through;text-decoration-color:${K.r}cc;text-decoration-thickness:5px;color:#C9D3E2">“La NOM-035 es solo un cuestionario”</div>
<div style="position:absolute;left:60px;top:520px;background:${K.t};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">LA REALIDAD</div>
<div style="position:absolute;left:60px;right:60px;top:600px;display:flex;flex-direction:column;gap:26px">${[['📝', 'Una política de prevención', 'de riesgos psicosociales, escrita y difundida'], ['🔎', 'Identificar y analizar', 'los factores de riesgo de tu centro de trabajo'], ['🛠️', 'Medidas concretas', 'para prevenir y controlar lo que encuentres'], ['📂', 'Registros y seguimiento', 'no una encuesta que se archiva']].map(([e, t, d]) => `<div style="display:flex;gap:22px;align-items:center"><div style="width:84px;height:84px;border-radius:24px;background:${K.bg2};display:grid;place-items:center;font-size:42px;flex-shrink:0">${e}</div><div><div style="font-size:40px;font-weight:800">${t}</div><div style="font-size:28px;color:${K.s}">${d}</div></div></div>`).join('')}</div>
${firma()}`;
// Comparativa finanzas (miércoles)
const malo2 = [['📋', 'Copia el del año pasado', 'más un porcentaje “por si acaso”'], ['🤷', 'Gastos sin dueño', 'nadie responde por cada partida'], ['📅', 'Se revisa en diciembre', 'cuando ya no hay nada que corregir'], ['✂️', 'Recortes parejos', 'a todo por igual, sirva o no']];
const bueno2 = [['🎯', 'Cada gasto, un resultado', 'que se puede medir'], ['🙋', 'Un responsable por partida', 'que rinde cuentas'], ['📈', 'Revisión mensual', 'para corregir a tiempo'], ['🔁', 'Recortas lo que no da', 'y reinviertes en lo que sí']];
P.info_presupuesto = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:60px;text-align:center">¿Tu presupuesto<br><span class="or" style="font-size:84px">trabaja para ti?</span></div>
<div style="position:absolute;left:60px;right:60px;top:330px;text-align:center;font-size:30px;color:${K.s};line-height:1.35">Lo que veo en muchas empresas<br>vs. lo que sí funciona.</div>
<div style="position:absolute;left:180px;right:180px;top:440px;height:3px;background:${K.o}"></div>
<div class="up" style="position:absolute;left:60px;top:480px;font-size:34px"><span class="rd">✕ Por inercia</span></div>
<div class="up" style="position:absolute;left:570px;top:480px;font-size:34px"><span class="ac">✓ Por resultados</span></div>
${col(malo2, K.r, 60)}${col(bueno2, K.t, 570)}
<div style="position:absolute;left:540px;top:490px;width:2px;height:640px;background:rgba(255,255,255,.15)"></div>
${firma()}`;
// Humor laboral (jueves, serie "Jueves de realidad con humor")
P.humor_ley_silla = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:44px;font-weight:600;line-height:1.38">
— Gerente: Aquí siempre se ha trabajado de pie.<br>— Cajera: ¿Y si me pongo una silla?<br>— Gerente: Las sillas son para los clientes.<br>— La Ley Silla:</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden">
 <img src="${F('seria')}" style="position:absolute;left:0;top:-420px;width:960px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:66px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">¿Perdón? 🪑</div></div>
${firma(true)}`;
// Frase sin foto (viernes)
P.frase_fundador = `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 90% 60% at 50% 100%,#123b4a,${K.bg})"></div>
<div style="position:absolute;left:70px;top:120px;font-family:PF,serif;font-size:220px;line-height:1;color:${K.t};opacity:.6">“</div>
<div style="position:absolute;left:80px;right:80px;top:400px;font-family:PF,serif;font-weight:700;font-size:72px;line-height:1.15">No construí CheckONOFF para vigilar a nadie.<br><span style="color:${K.o}">Lo construí para que nadie trabaje horas que no se pagan… ni se paguen horas que no se trabajaron.</span></div>
<div style="position:absolute;left:80px;top:1080px;font-size:28px;font-weight:700;letter-spacing:.14em;color:${K.s}">— DR. GARIBALDI CORONA · FUNDADOR</div>
${firma()}`;

// Nota a mano (referencia: post de Alexis Ibarra "REINGRESO", 48 reacciones en 3 h): hoja de libreta, letra a mano, resaltador, firma.
const MANO = `@font-face{font-family:Mano;font-weight:700;src:url(${b64('kalam_700.ttf', 'font/ttf')})}`;
const hl = (t, c = '#FFE36E') => `<span style="background:linear-gradient(transparent 38%,${c} 38%,${c} 88%,transparent 88%);padding:0 6px">${t}</span>`;
const flecha = `<span style="color:#F06B7A;font-family:IT,sans-serif;font-weight:800;margin-right:18px">→</span>`;
P.nota_control = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:60px;color:#1d2433">${hl('REGISTRO DE JORNADA')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:62px;line-height:1.28">
  Registrar la hora de entrada no es desconfiar de tu equipo:<br>${hl('es proteger a los dos.', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('Protege al trabajador.')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Cada hora extra queda probada y se paga.</div></div>
   <div>${flecha}${hl('Protege a la empresa.')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Pagas lo trabajado, ni más ni menos.</div></div>
   <div>${flecha}${hl('Se acaban las discusiones.')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Nadie pelea por "a qué hora llegó".</div></div>
   <div>${flecha}${hl('Y desde 2027 es obligatorio.')}<div style="font-size:36px;margin:4px 0 0 58px;color:#3a4152">El registro debe ser electrónico.</div></div>
  </div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

// Cartel de frase con marcatexto (referencia de Alexis Ibarra, 27/10/2026: 545 reacciones y 54 compartidos):
// fondo crema, letra negra muy gruesa, marcatexto amarillo/rosa en las palabras emocionales, rayitas de dibujo, sin foto.
const NUN = `@font-face{font-family:NU;font-weight:900;src:url(${b64('nunito_900.woff2', 'font/woff2')})}`;
const mk = (t, c = '#FFE36E') => `<span style="background:linear-gradient(100deg,transparent 1%,${c} 3%,${c} 96%,transparent 99%);border-radius:10px 4px 12px 6px;padding:0 12px;box-decoration-break:clone;-webkit-box-decoration-break:clone">${t}</span>`;
const rayas = (x, y, c, rot = 0) => `<svg style="position:absolute;left:${x}px;top:${y}px;transform:rotate(${rot}deg)" width="90" height="120" viewBox="0 0 90 120"><g stroke="${c}" stroke-width="9" stroke-linecap="round"><line x1="20" y1="14" x2="44" y2="38"/><line x1="8" y1="60" x2="44" y2="60"/><line x1="20" y1="106" x2="44" y2="82"/></g></svg>`;
const subr = (w, c = '#F06B7A') => `<svg width="${w}" height="22" viewBox="0 0 ${w} 22" style="display:block;margin:8px auto 0"><path d="M6 14 Q ${w / 2} 2 ${w - 6} 12" stroke="${c}" stroke-width="7" fill="none" stroke-linecap="round"/></svg>`;
P.cartel_desconexion = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:70px;line-height:1.05;white-space:nowrap">Ese WhatsApp de trabajo</div>
 <div style="font-size:88px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('a las 10 de la noche')}</div>
 <div style="font-size:56px;line-height:1.3;margin-top:26px;white-space:nowrap">interrumpe ${mk('una cena familiar', '#F7A1AC')}</div>
 <div style="font-size:56px;line-height:1.3;white-space:nowrap">o el descanso de ${mk('quien entra a las 7.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Y si esperas respuesta inmediata,<br>tu equipo sigue a tu disposición.${subr(560)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:86px;line-height:1.1">No todo es urgente.</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">Respetar la hora de salida<br>también es liderar.${subr(380)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;

P.cartel_descanso = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:70px;line-height:1.05;white-space:nowrap">Ese "nomás un ratito"</div>
 <div style="font-size:88px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('en domingo')}</div>
 <div style="font-size:56px;line-height:1.3;margin-top:26px;white-space:nowrap">se lleva ${mk('el único día', '#F7A1AC')}</div>
 <div style="font-size:56px;line-height:1.3;white-space:nowrap">que alguien tenía ${mk('para su familia.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">El descanso semanal no es un favor:<br>es parte del trabajo bien hecho.${subr(560)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:68px">Descansar también rinde.</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">Cuidar el domingo<br>también es liderar.${subr(380)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;

// ===== Semana 46 =====
// Mito sin foto (martes 10/11)
P.mito_extras = `<div style="position:absolute;inset:0;background:${K.bg}"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.r};color:#fff;font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">MITO DE RRHH</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:72px;text-decoration:line-through;text-decoration-color:${K.r}cc;text-decoration-thickness:5px;color:#C9D3E2">“Si las pago, que trabajen las horas extra que quieran”</div>
<div style="position:absolute;left:60px;top:560px;background:${K.t};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">LA LEY DICE (ARTS. 66 Y 68 LFT)</div>
<div style="position:absolute;left:60px;right:60px;top:640px;display:flex;flex-direction:column;gap:24px">${[['⏱️', 'Máximo 4 h extra al día', 'y no más de 4 días a la semana'], ['📊', 'Hasta 9 h a la semana al doble', 'en 2026 y 2027'], ['💸', 'Lo que pase se paga triple', 'y aun así tiene tope'], ['🚫', 'Nunca más de 12 h en un día', 'sumando jornada y extra']].map(([e, t, d]) => `<div style="display:flex;gap:22px;align-items:center"><div style="width:84px;height:84px;border-radius:24px;background:${K.bg2};display:grid;place-items:center;font-size:44px;flex:none">${e}</div><div><div style="font-size:40px;font-weight:800">${t}</div><div style="font-size:28px;color:${K.s}">${d}</div></div></div>`).join('')}</div>
${firma()}`;
// Comparativa (miércoles 11/11)
const malo46 = [['✍️', 'Se escribe después', 'a la hora que dice quien llega'], ['🙈', 'Nadie la revisa', 'hasta que hay un problema'], ['⚖️', 'No prueba nada', 'en una demanda o inspección'], ['🗂️', 'Se pierde o se moja', 'y con ella la evidencia']];
const bueno46 = [['🕒', 'Hora real', 'la pone el sistema, no la pluma'], ['🙋', 'Quién registró', 'cada checada identificada'], ['🔎', 'Cambios con rastro', 'cualquier corrección queda registrada'], ['📄', 'Reporte en minutos', 'para la quincena o la autoridad']];
P.info_registro = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:58px;text-align:center">Registro de jornada:<br><span class="or" style="font-size:80px">libreta vs. electrónico</span></div>
<div style="position:absolute;left:60px;right:60px;top:330px;text-align:center;font-size:30px;color:${K.s};line-height:1.35">Desde 2027 la ley pide el electrónico<br>(art. 132 fr. XXXIV LFT).</div>
<div style="position:absolute;left:180px;right:180px;top:440px;height:3px;background:${K.o}"></div>
<div class="up" style="position:absolute;left:60px;top:480px;font-size:34px"><span class="rd">✕ Libreta</span></div>
<div class="up" style="position:absolute;left:570px;top:480px;font-size:34px"><span class="ac">✓ Electrónico</span></div>
${col(malo46, K.r, 60)}${col(bueno46, K.t, 570)}
<div style="position:absolute;left:540px;top:490px;width:2px;height:640px;background:rgba(255,255,255,.15)"></div>
${firma()}`;
// Humor (jueves 12/11, "Jueves de realidad con humor")
P.humor_libreta = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:44px;font-weight:600;line-height:1.38">
— Jefe: Llegaste 9:20.<br>— Empleado: No, en la libreta dice 9:00.<br>— Jefe: ¿Y quién la llenó?<br>— Empleado: …yo.</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden;background:#111">
 <img src="${F('asombro')}" style="position:absolute;left:-200px;top:-40px;width:1360px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:62px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">La libreta: 📒😶</div></div>
${firma(true)}`;
// Cartel con marcatexto (viernes 13/11)
P.cartel_medir = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:70px;line-height:1.05;white-space:nowrap">Medir la jornada</div>
 <div style="font-size:88px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('no es desconfiar.')}</div>
 <div style="font-size:56px;line-height:1.3;margin-top:26px;white-space:nowrap">Es que ${mk('cada hora extra', '#F7A1AC')}</div>
 <div style="font-size:56px;line-height:1.3;white-space:nowrap">${mk('se pague', '#F7A1AC')} y ninguna sobre.</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Lo que no se mide, se discute.<br>Lo que se mide, se resuelve.${subr(560)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:68px">Medir también es cuidar.</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">A tu gente<br>y a tu empresa.${subr(380)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;

// Nota a mano (viernes 13/11): finanzas, control de gastos
P.nota_gastos = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:56px;color:#1d2433">${hl('ANTES DE GASTAR')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:60px;line-height:1.28">
  Un gasto no es caro o barato:<br>${hl('es útil o no lo es.', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('¿Qué resultado compra?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Si no sabes qué mejora, todavía no lo apruebes.</div></div>
   <div>${flecha}${hl('¿Cómo lo vas a medir?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Un número antes y uno después.</div></div>
   <div>${flecha}${hl('¿Quién responde por él?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Gasto sin dueño, gasto sin control.</div></div>
   <div>${flecha}${hl('¿Cuándo lo revisamos?')}<div style="font-size:36px;margin:4px 0 0 58px;color:#3a4152">Fecha fija para seguir o cortar.</div></div>
  </div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

// ===== Semana 47 =====
// Lunes 16/11 · Mito (art. 64 LFT)
P.mito_comida = `<div style="position:absolute;inset:0;background:${K.bg}"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.r};color:#fff;font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">MITO DE RRHH</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:72px;text-decoration:line-through;text-decoration-color:${K.r}cc;text-decoration-thickness:5px;color:#C9D3E2">“Si come en su lugar, no pierde tiempo de trabajo”</div>
<div style="position:absolute;left:60px;top:560px;background:${K.t};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">LA LEY DICE (ARTS. 63 Y 64 LFT)</div>
<div style="position:absolute;left:60px;right:60px;top:640px;display:flex;flex-direction:column;gap:24px">${[['🍽️', 'Jornada continua', 'lleva al menos 30 min de descanso'], ['🪑', 'Si no puede salir a comer', 'ese tiempo cuenta como trabajado'], ['⏱️', 'Se suma a la jornada', 'y puede volverse tiempo extra'], ['🩺', 'Y el cuerpo lo cobra', 'cansancio, errores y accidentes']].map(([e, t, d]) => `<div style="display:flex;gap:22px;align-items:center"><div style="width:84px;height:84px;border-radius:24px;background:${K.bg2};display:grid;place-items:center;font-size:44px;flex:none">${e}</div><div><div style="font-size:40px;font-weight:800">${t}</div><div style="font-size:28px;color:${K.s}">${d}</div></div></div>`).join('')}</div>
${firma()}`;
// Martes 17/11 · Comparativa antes vs. ahora (DOF 01/05/2026)
const antes47 = [['3️⃣', '3 h extra al día', 'máximo 3 veces por semana'], ['♾️', 'Horas triples sin tope', 'semanal'], ['🧒', 'Menores de 16', 'sin tiempo extra'], ['📒', 'Registro libre', 'sin regla electrónica']];
const ahora47 = [['4️⃣', 'Hasta 4 h al día', 'máximo 4 días por semana'], ['🔒', 'Triples: máx. 4 h', 'a la semana'], ['🧑', 'Menores de 18', 'sin tiempo extra'], ['💻', 'Registro electrónico', 'reglas desde el 01/01/2027']];
P.info_antes_ahora = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:58px;text-align:center">Horas extra:<br><span class="or" style="font-size:80px">antes vs. ahora</span></div>
<div style="position:absolute;left:60px;right:60px;top:330px;text-align:center;font-size:30px;color:${K.s};line-height:1.35">Reforma laboral publicada en el DOF el 01/05/2026<br>(arts. 66, 68 y 132 fr. XXXIV LFT).</div>
<div style="position:absolute;left:180px;right:180px;top:440px;height:3px;background:${K.o}"></div>
<div class="up" style="position:absolute;left:60px;top:480px;font-size:34px"><span class="rd">✕ Antes</span></div>
<div class="up" style="position:absolute;left:570px;top:480px;font-size:34px"><span class="ac">✓ Ahora</span></div>
${col(antes47, K.r, 60)}${col(ahora47, K.t, 570)}
<div style="position:absolute;left:540px;top:490px;width:2px;height:640px;background:rgba(255,255,255,.15)"></div>
${firma()}`;
// Miércoles 18/11 · Cartel con marcatexto
P.cartel_cansancio = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:70px;line-height:1.05;white-space:nowrap">El cansancio</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('no sale en la nómina.')}</div>
 <div style="font-size:60px;line-height:1.3;margin-top:26px;white-space:nowrap">Sale en ${mk('los errores,', '#F7A1AC')}</div>
 <div style="font-size:60px;line-height:1.3;white-space:nowrap">${mk('los accidentes', '#F7A1AC')} y las renuncias.</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Por eso la ley pone topes:<br>12 horas al día, como máximo.${subr(560)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Cuidar el horario</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">también es cuidar<br>el negocio.${subr(380)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;
// Jueves 19/11 · Jueves de realidad con humor
P.humor_nomina = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:42px;font-weight:600;line-height:1.38">
— Jefe: ¿Cuántas horas extra hubo esta quincena?<br>— RRHH: Según la libreta, cero.<br>— Jefe: ¿Y por qué subió la nómina?<br>— RRHH: …según la libreta, cero.</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden;background:#f6f5f2">
 <img src="${F('duda_libreta')}" style="position:absolute;left:-40px;top:-170px;width:1040px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:62px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">El jefe: 🤔📒</div></div>
${firma(true)}`;
// Viernes 20/11 · Nota a mano (finanzas)
P.nota_contratar = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:56px;color:#1d2433">${hl('ANTES DE CONTRATAR')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:58px;line-height:1.28">
  Más gente no siempre es<br>${hl('más resultado.', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('¿Es carga real o mal reparto?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Revisa turnos antes de sumar plazas.</div></div>
   <div>${flecha}${hl('¿Cuánto pagas hoy de extra?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Ese número dice si la plaza se paga sola.</div></div>
   <div>${flecha}${hl('¿Qué resultado va a medir?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Puesto sin meta, gasto sin control.</div></div>
   <div>${flecha}${hl('¿Quién lo va a formar?')}<div style="font-size:36px;margin:4px 0 0 58px;color:#3a4152">Sin inducción, la rotación llega rápido.</div></div>
  </div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

// ===== Semana 48 =====
// Lunes 23/11 · Cartel con marcatexto
P.cartel_septimo = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:70px;line-height:1.05;white-space:nowrap">El día de descanso</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('no es un premio.')}</div>
 <div style="font-size:60px;line-height:1.3;margin-top:26px;white-space:nowrap">Es lo que ${mk('recarga al equipo', '#F7A1AC')}</div>
 <div style="font-size:60px;line-height:1.3;white-space:nowrap">para la ${mk('siguiente semana.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Por cada 6 días de trabajo,<br>1 de descanso con salario íntegro.${subr(560)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Respetar el descanso</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">también es productividad.${subr(380)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;
// Martes 24/11 · Infografía de lista
P.info_senales = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:56px;text-align:center">5 señales de que tu registro<br><span class="or" style="font-size:78px">no está listo para 2027</span></div>
<div style="position:absolute;left:60px;right:60px;top:320px;text-align:center;font-size:28px;color:${K.s}">Desde el 01/01/2027 aplican las reglas del registro electrónico (art. 132 fr. XXXIV LFT).</div>
<div style="position:absolute;left:70px;right:70px;top:430px;display:flex;flex-direction:column;gap:30px">${[['📒','Es una libreta o una lista en papel','la ley pide medios electrónicos'],['✏️','Se corrige sin dejar rastro','no sabes quién cambió qué'],['🕐','Solo anota la entrada','falta el fin de la jornada'],['🗂️','Sacar un reporte toma días','y la autoridad lo puede pedir'],['🤝','Nadie lo acordó con el equipo','acordado, hace prueba plena']].map(([e,t,d],i)=>`<div style="display:flex;gap:22px;align-items:center"><div style="width:84px;height:84px;border-radius:24px;background:${K.bg2};display:grid;place-items:center;font-size:44px;flex:none">${e}</div><div><div style="font-size:38px;font-weight:800"><span class="ac">${i+1}.</span> ${t}</div><div style="font-size:27px;color:${K.s}">${d}</div></div></div>`).join('')}</div>
${firma()}`;
// Miércoles 25/11 · Adivina el dato
P.dato_hora2030 = `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 0%,#1d3a66,${K.bg})"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.o};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">ADIVINA EL DATO</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:64px">Salario diario de $400.<br><span class="or">¿Cuánto vale una hora extra triple en 2030?</span></div>
<div style="position:absolute;left:60px;right:60px;top:560px;display:flex;flex-direction:column;gap:26px">${[['A','$150'],['B','$165'],['C','Casi $180']].map(([l,v])=>`<div style="display:flex;align-items:center;gap:26px;background:${K.bg2};border-radius:24px;padding:26px 34px"><div style="width:72px;height:72px;border-radius:50%;background:${K.t};color:${K.bg};display:grid;place-items:center;font-size:40px;font-weight:800">${l}</div><div style="font-size:54px;font-weight:800">${v}</div></div>`).join('')}</div>
<div style="position:absolute;left:60px;right:60px;top:1010px;font-size:26px;color:${K.s};line-height:1.35">Ejemplo con un método que reparte la semana en 6 días (jornada de 40 h en 2030). Respuesta en los comentarios.</div>
${firma()}`;
// Jueves 26/11 · Jueves de realidad con humor
P.humor_vacaciones = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:42px;font-weight:600;line-height:1.38">
— RRHH: Juan checó a las 7:59.<br>— Jefe: Qué puntual.<br>— RRHH: Juan está de vacaciones.<br>— Jefe: …qué comprometido.</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden;background:#eee">
 <img src="${F('facepalm')}" style="position:absolute;left:-30px;top:-120px;width:1020px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:58px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">El reloj checador: 🤷</div></div>
${firma(true)}`;
// Viernes 27/11 · Nota a mano (finanzas)
P.nota_diciembre = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:56px;color:#1d2433">${hl('ANTES DE DICIEMBRE')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:58px;line-height:1.28">
  Cerrar el año también<br>${hl('es planear el siguiente.', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('¿El aguinaldo ya está apartado?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Que no salga de la caja del mes.</div></div>
   <div>${flecha}${hl('¿Cuántas vacaciones quedan?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Días acumulados también son un pasivo.</div></div>
   <div>${flecha}${hl('¿Hay horas extra sin pagar?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Mejor hoy que en una demanda.</div></div>
   <div>${flecha}${hl('¿El presupuesto 2027 ya usa 46 h?')}<div style="font-size:36px;margin:4px 0 0 58px;color:#3a4152">Menos horas, mismo salario.</div></div>
  </div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

// ===== Semana 49 =====
// Lunes 30/11 · Mito sin foto (art. 61 y 66 LFT)
P.mito_48h = `<div style="position:absolute;inset:0;background:${K.bg}"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.r};color:#fff;font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">MITO DE RRHH</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:72px;text-decoration:line-through;text-decoration-color:${K.r}cc;text-decoration-thickness:5px;color:#C9D3E2">“Si la semana suma 48 horas, estamos en regla”</div>
<div style="position:absolute;left:60px;top:560px;background:${K.t};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">LA LEY DICE (ARTS. 61 Y 66 LFT)</div>
<div style="position:absolute;left:60px;right:60px;top:640px;display:flex;flex-direction:column;gap:24px">${[['☀️','Jornada diurna: máximo 8 h al día','desde mayo importa cada día, no solo la semana'],['🗓️','Lunes a jueves 10 h + viernes 8 h','suma 48, pero son 40 ordinarias + 8 extra'],['💸','Esas 8 h se pagan como horas extra','al doble, dentro de los topes'],['📉','En 2027 el tope semanal baja a 46 h','y la cuenta cambia otra vez']].map(([e,t,d])=>`<div style="display:flex;gap:22px;align-items:center"><div style="width:84px;height:84px;border-radius:24px;background:${K.bg2};display:grid;place-items:center;font-size:44px;flex:none">${e}</div><div><div style="font-size:36px;font-weight:800">${t}</div><div style="font-size:26px;color:${K.s}">${d}</div></div></div>`).join('')}</div>
${firma()}`;
// Martes 1/12 · Comparativa (caso de nómina, salario $500/día)
const filaB = (a, b, c, k) => `<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;padding:18px 24px;font-size:30px;${k ? 'border-top:1px solid rgba(255,255,255,.12)' : ''}"><div style="color:${K.s}">${a}</div><div style="text-align:right">${b}</div><div style="text-align:right">${c}</div></div>`;
P.info_bono = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:56px;text-align:center">El mismo recibo,<br><span class="or" style="font-size:78px">otro problema</span></div>
<div style="position:absolute;left:60px;right:60px;top:320px;text-align:center;font-size:28px;color:${K.s};line-height:1.35">Salario de $500 diarios · 9 h dobles y 6 h triples en la semana.<br>Desde el 01/05/2026: máximo 4 h triples a la semana (art. 68 LFT).</div>
<div style="position:absolute;left:60px;right:60px;top:450px;background:${K.bg2};border-radius:28px;overflow:hidden">
<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;padding:22px 24px;font-size:26px;font-weight:800;letter-spacing:.06em;background:rgba(255,255,255,.06)"><div></div><div style="text-align:right" class="ac">ANTES · BIEN</div><div style="text-align:right" class="rd">HOY · MAL</div></div>
${filaB('Sueldo','$3,000','$3,000',0)}${filaB('Horas dobles','9 h · $1,125','9 h · $1,125',1)}${filaB('Horas triples','6 h · $1,125','4 h · $750',1)}${filaB('“Bono”','—','<span class="rd" style="font-weight:800">$375</span>',1)}
<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;padding:22px 24px;font-size:34px;font-weight:800;border-top:2px solid ${K.o}"><div>Total</div><div style="text-align:right">$5,250</div><div style="text-align:right">$5,250</div></div></div>
<div style="position:absolute;left:60px;right:60px;top:1010px;font-size:32px;line-height:1.35;text-align:center">Los $375 son las 2 h triples que ya no caben.<br><span class="or" style="font-weight:800">El registro dice una cosa y el recibo otra.</span></div>
${firma()}`;
// Miércoles 2/12 · Cartel con marcatexto (art. 68 LFT)
P.cartel_diciembre = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:66px;line-height:1.05;white-space:nowrap">En diciembre todos quieren</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('cerrar el año.')}</div>
 <div style="font-size:58px;line-height:1.3;margin-top:26px;white-space:nowrap">Pero el cansancio ${mk('no se cierra', '#F7A1AC')}</div>
 <div style="font-size:58px;line-height:1.3;white-space:nowrap">con ${mk('una jornada de 14 horas.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Jornada + horas extra:<br>máximo 12 horas en un día.${subr(520)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Temporada alta</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">no es temporada sin límites.${subr(420)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;
// Jueves 3/12 · Jueves de realidad con humor
P.humor_gerente = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:42px;font-weight:600;line-height:1.38">
— Dueño: ¿Por qué el gerente no checa?<br>— RRHH: Es de confianza.<br>— Abogado: ¿Y tiene horario?<br>— RRHH: Sí, de 8 a 8.</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden;background:#eee">
 <img src="${F('exasperada')}" style="position:absolute;left:-330px;top:-30px;width:1600px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:58px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">El abogado:</div></div>
${firma(true)}`;
// Viernes 4/12 · Nota a mano (cierre de año)
P.nota_cierre = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:56px;color:#1d2433">${hl('ANTES DEL 1 DE ENERO')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:58px;line-height:1.28">
  Cuatro preguntas que<br>${hl('vale la pena hacerse hoy:', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('¿Registro y nómina cuadran?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Días, faltas y horas extra.</div></div>
   <div>${flecha}${hl('¿Alguien pasó de 4 h triples?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Es el tope semanal desde mayo.</div></div>
   <div>${flecha}${hl('¿Hay "bonos" que son horas?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">El recibo tiene que poder explicarse.</div></div>
   <div>${flecha}${hl('¿Todos registran?')}<div style="font-size:36px;margin:4px 0 0 58px;color:#3a4152">Gerentes incluidos. Las reglas arrancan en 2027.</div></div>
  </div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

// ===== Semana 50 =====
// Lunes 7/12 · Cartel con marcatexto (art. 71 LFT, prima dominical)
P.cartel_domingo = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:66px;line-height:1.05;white-space:nowrap">El domingo de la posada</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('también es domingo.')}</div>
 <div style="font-size:58px;line-height:1.3;margin-top:26px;white-space:nowrap">Quien trabaja ese día</div>
 <div style="font-size:58px;line-height:1.3;white-space:nowrap">${mk('no lo hace de favor.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Prima dominical: al menos 25% más<br>sobre el salario de ese día.${subr(520)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Saber quién vino</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">es el primer paso para pagarlo bien.${subr(420)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;
// Martes 8/12 · Cartel con marcatexto (art. 132 fr. XXXIV LFT, registro electrónico)
P.cartel_registro = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:66px;line-height:1.05;white-space:nowrap">Faltan menos de 4 semanas</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('para enero.')}</div>
 <div style="font-size:58px;line-height:1.3;margin-top:26px;white-space:nowrap">Y una lista de papel</div>
 <div style="font-size:58px;line-height:1.3;white-space:nowrap">${mk('no es un registro electrónico.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Las reglas de la STPS para el registro<br>de jornada aplican desde el 01/01/2027.${subr(520)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Empezar en diciembre</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">sale mejor que empezar con prisa.${subr(420)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;
// Miércoles 9/12 · Cartel con marcatexto (arts. 66 y 68 LFT)
P.cartel_turno = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:66px;line-height:1.05;white-space:nowrap">Un turno de 13 horas</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('no es compromiso.')}</div>
 <div style="font-size:58px;line-height:1.3;margin-top:26px;white-space:nowrap">Es cansancio, errores</div>
 <div style="font-size:58px;line-height:1.3;white-space:nowrap">y ${mk('un límite que se pasó.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Máximo 4 horas extra al día.<br>Jornada + extra: máximo 12 horas.${subr(520)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Cuidar al equipo</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">también es planear los turnos.${subr(420)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;
// Martes 8/12 · Comparativa mal vs bien (art. 132 fr. XXXIV y 994 LFT)
const malo50 = [['✍️', 'Se llena al final del día', 'con la hora que alguien recuerda'], ['🙈', 'No dice quién firmó', 'ni si alguien firmó por otro'], ['⚖️', 'No es registro electrónico', 'lo que pide el art. 132 fr. XXXIV'], ['💸', 'Multa de 250 a 5,000 UMA', 'por incumplir el registro (art. 994)']];
const bueno50 = [['🕒', 'Inicio y fin reales', 'de cada jornada, cada día'], ['🙋', 'Identifica a cada persona', 'registros completos y en orden'], ['📄', 'Reportes en minutos', 'para la autoridad o una controversia'], ['🤝', 'Acordado con el equipo', 'así vale como prueba plena']];
P.info_papel = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:58px;text-align:center">Enero 2027:<br><span class="or" style="font-size:80px">¿tu registro pasa?</span></div>
<div style="position:absolute;left:60px;right:60px;top:330px;text-align:center;font-size:30px;color:${K.s};line-height:1.35">Las reglas de la STPS para el registro electrónico<br>aplican desde el 01/01/2027 (art. 132 fr. XXXIV LFT).</div>
<div style="position:absolute;left:180px;right:180px;top:440px;height:3px;background:${K.o}"></div>
<div class="up" style="position:absolute;left:60px;top:480px;font-size:30px"><span class="rd">✕ Lista de papel</span></div>
<div class="up" style="position:absolute;left:570px;top:480px;font-size:30px"><span class="ac">✓ Registro electrónico</span></div>
${col(malo50, K.r, 60)}${col(bueno50, K.t, 570)}
<div style="position:absolute;left:540px;top:490px;width:2px;height:640px;background:rgba(255,255,255,.15)"></div>
${firma()}`;
// Miércoles 9/12 · Mito con foto (arts. 66 y 68 LFT) · foto Unsplash ULR1gSVXcTw (asnava)
P.mito_turno13 = `<img src="${F('cansancio_muro')}" style="position:absolute;left:0;top:-640px;width:1080px">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,30,54,0) 30%,rgba(15,30,54,.88) 52%,${K.bg} 62%)"></div>
<div style="position:absolute;left:60px;top:56px;background:${K.r};color:#fff;font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">MITO DE DICIEMBRE</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:700px;font-size:62px;text-decoration:line-through;text-decoration-color:${K.r}cc;text-decoration-thickness:5px;color:#E3E9F2">“En temporada alta, 13 horas se valen”</div>
<div style="position:absolute;left:60px;top:880px;background:${K.t};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">LA LEY DICE (ARTS. 66 Y 68 LFT)</div>
<div style="position:absolute;left:60px;right:60px;top:960px;display:flex;flex-direction:column;gap:20px">${[['⏱️', 'Máximo 4 horas extra al día', 'y no más de 4 días a la semana'], ['🚫', 'Jornada + extra: máximo 12 h', 'en un solo día, sin excepción por temporada']].map(([e, t, d]) => `<div style="display:flex;gap:22px;align-items:center"><div style="width:84px;height:84px;border-radius:24px;background:${K.bg2};display:grid;place-items:center;font-size:44px;flex:none">${e}</div><div><div style="font-size:38px;font-weight:800">${t}</div><div style="font-size:26px;color:${K.s}">${d}</div></div></div>`).join('')}</div>
${firma()}`;
// Jueves 10/12 · Jueves de realidad con humor
P.humor_posada = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:42px;font-weight:600;line-height:1.38">
— Gerente: La posada acaba a las 11.<br>— RRHH: ¿Y quién recoge después?<br>— Gerente: Los de siempre.<br>— RRHH: ¿Y quién checa su salida?</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden;background:#eee">
 <img src="${F('agobiada')}" style="position:absolute;left:-420px;top:-20px;width:1500px">
 <div style="position:absolute;left:40px;bottom:40px;font-size:58px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">RRHH el lunes:</div></div>
${firma(true)}`;
// Viernes 11/12 · Nota a mano (antes de la segunda quincena)
P.nota_quincena = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:56px;color:#1d2433">${hl('ANTES DE LA QUINCENA')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:58px;line-height:1.28">
  Diciembre se revisa<br>${hl('antes de pagar, no después.', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('¿Quién trabajó en domingo?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Prima dominical: al menos 25% más.</div></div>
   <div>${flecha}${hl('¿Alguien pasó de 12 h en un día?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Jornada + extra ya no puede pasar de ahí.</div></div>
   <div>${flecha}${hl('¿Más de 4 h triples?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Es el tope semanal desde mayo.</div></div>
   <div>${flecha}${hl('¿Checador y recibo cuadran?')}<div style="font-size:36px;margin:4px 0 0 58px;color:#3a4152">Si no, hay horas extra sin pagar.</div></div>
  </div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

// ---------- Semana 51 ----------
// Lunes 14/12 · Mito sin foto (art. 132 fr. XXXIV LFT; casos difíciles del registro)
P.mito_directivo = `<div style="position:absolute;inset:0;background:${K.bg}"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.r};color:#fff;font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">MITO DE RRHH</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:72px;text-decoration:line-through;text-decoration-color:${K.r}cc;text-decoration-thickness:5px;color:#C9D3E2">“Los gerentes no tienen que checar”</div>
<div style="position:absolute;left:60px;top:500px;background:${K.t};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">LO QUE CONVIENE SABER</div>
<div style="position:absolute;left:60px;right:60px;top:580px;display:flex;flex-direction:column;gap:26px">${[['📋', 'Registro de la jornada de cada trabajador', 'art. 132 fr. XXXIV LFT, reglas desde 01/01/2027'], ['👔', 'Con contrato laboral y horario', 'lo más prudente es que también registre'], ['⚖️', 'Sin registro, la empresa pierde su prueba', 'en una demanda por horas extra o despido'], ['👀', 'El equipo lo nota', '“si el jefe no checa, ¿por qué yo sí?”']].map(([e, t, d]) => `<div style="display:flex;gap:22px;align-items:center"><div style="width:84px;height:84px;border-radius:24px;background:${K.bg2};display:grid;place-items:center;font-size:44px;flex:none">${e}</div><div><div style="font-size:36px;font-weight:800">${t}</div><div style="font-size:26px;color:${K.s}">${d}</div></div></div>`).join('')}</div>
${firma()}`;
// Martes 15/12 · Comparativa: cuando alguien olvida checar
const malo51 = [['❌', 'Marcar falta automática', 'aunque haya prueba de que vino'], ['✍️', 'Llenarlo a mano después', 'sin firma ni respaldo'], ['🤷', 'Pagar “por si acaso”', 'días sin registro = alerta'], ['🔁', 'Dejarlo pasar cada semana', 'sin regla en el reglamento']];
const bueno51 = [['⏰', 'Aviso a RRHH en 30 min', 'regla clara en el reglamento interior'], ['🖊️', 'Justificación de incidencia', 'firmada por la persona y su jefe'], ['📂', 'Evidencia guardada', 'junto al registro de ese día'], ['📈', 'Reincidencia con consecuencia', 'prevista en el reglamento']];
P.info_olvido = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:58px;text-align:center">Olvidó checar:<br><span class="or" style="font-size:80px">¿y ahora qué?</span></div>
<div style="position:absolute;left:60px;right:60px;top:330px;text-align:center;font-size:30px;color:${K.s};line-height:1.35">Si hay evidencia de que sí trabajó, no se descuenta.<br>Pero tampoco se paga sin dejar constancia.</div>
<div style="position:absolute;left:180px;right:180px;top:440px;height:3px;background:${K.o}"></div>
<div class="up" style="position:absolute;left:60px;top:480px;font-size:30px"><span class="rd">✕ Lo que complica</span></div>
<div class="up" style="position:absolute;left:570px;top:480px;font-size:30px"><span class="ac">✓ Lo que protege</span></div>
${col(malo51, K.r, 60)}${col(bueno51, K.t, 570)}
<div style="position:absolute;left:540px;top:490px;width:2px;height:640px;background:rgba(255,255,255,.15)"></div>
${firma()}`;
// Miércoles 16/12 · Adivina el dato (arts. 60 y 61 LFT)
P.dato_jornada = `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 0%,#1d3a66,${K.bg})"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.o};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">ADIVINA EL DATO</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:66px">Turno de <span class="or" style="white-space:nowrap">4:00 p. m.</span> a <span class="or" style="white-space:nowrap">11:30 p. m.</span><br>¿Qué jornada es?</div>
${opc('A', 'Diurna', 60)}${opc('B', 'Mixta', 390)}${opc('C', 'Nocturna', 720)}
<div style="position:absolute;left:60px;right:60px;top:1080px;text-align:center;font-size:34px;font-weight:700;color:${K.t}">Responde con A, B o C 👇 · la respuesta va al final del post</div>
${firma()}`;
// Jueves 17/12 · Jueves de realidad con humor (aviso de privacidad del checador)
P.humor_huella = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:42px;font-weight:600;line-height:1.38">
— Sistemas: Ya pusimos checador con huella.<br>— Jurídico: ¿Y el aviso de privacidad?<br>— Sistemas: ¿El qué?<br>— Jurídico: …</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden;background:linear-gradient(160deg,#FFE9A8,#F5B841)">
 <div style="position:absolute;left:0;right:0;top:70px;text-align:center;font-size:430px;line-height:1">😐</div>
 <div style="position:absolute;left:40px;bottom:40px;font-size:58px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">Jurídico en 2027:</div></div>
${firma(true)}`;
// Miércoles 16/12 · Cartel con marcatexto (arts. 66 y 68 LFT)
P.cartel_pagar = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:170px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:66px;line-height:1.05;white-space:nowrap">Pagar las horas extra</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('no corrige el exceso.')}</div>
 <div style="font-size:58px;line-height:1.3;margin-top:26px;white-space:nowrap">Solo lo deja</div>
 <div style="font-size:58px;line-height:1.3;white-space:nowrap">${mk('por escrito.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:42px;letter-spacing:-.01em;line-height:1.25;color:#2b2b2b;margin-top:56px">Máximo 4 horas extra al día.<br>Jornada + extra: máximo 12 horas.${subr(520)}</div>
 <div style="margin-top:84px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Planear el turno</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">cuesta menos que corregirlo.${subr(420)}</div>
</div>
${rayas(14, 290, '#F06B7A', 0)}${rayas(976, 590, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;

// Viernes 18/12 · Nota a mano: antes de vacaciones (reglas STPS del registro desde 01/01/2027)
P.nota_vacaciones = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:56px;color:#1d2433">${hl('ANTES DE VACACIONES')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:58px;line-height:1.28">
  Antes de cerrar el año,<br>${hl('cuatro preguntas para el líder.', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('¿Quién cubre el 24 y el 31?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Que nadie doble turno por cubrir.</div></div>
   <div>${flecha}${hl('¿Ya saben qué días descansan?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Avísalo por escrito, no en el pasillo.</div></div>
   <div>${flecha}${hl('¿Alguien no ha descansado?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Descansar también es prevención.</div></div>
   <div>${flecha}${hl('¿Tu registro llega listo a enero?')}<div style="font-size:36px;margin:4px 0 0 58px;color:#3a4152">Las reglas de la STPS aplican desde el 1/01/2027.</div></div>
  </div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

// ===== Semana 52 (21–25/12/2026) · reglas STPS del registro (DOF 16/12/2026) =====
// Lunes 21/12 · Cartel con marcatexto: el registro tiene calendario, la jornada no
P.cartel_calendario = `<style>${NUN}</style><div style="position:absolute;inset:0;background:#FBF7EE"></div>
<div style="position:absolute;left:50px;right:50px;top:150px;text-align:center;font-family:NU;font-weight:900;color:#111;letter-spacing:-.03em">
 <div style="font-size:66px;line-height:1.05;white-space:nowrap">El registro electrónico</div>
 <div style="font-size:84px;line-height:1.15;margin-top:6px;white-space:nowrap">${mk('tiene calendario.')}</div>
 <div style="font-size:58px;line-height:1.3;margin-top:26px;white-space:nowrap">La jornada de 46 horas</div>
 <div style="font-size:58px;line-height:1.3;white-space:nowrap">${mk('empieza el 1 de enero.', '#F7A1AC')}</div>
 <div style="font-family:IT;font-weight:500;font-size:38px;letter-spacing:-.01em;line-height:1.4;color:#2b2b2b;margin-top:50px">251 o más personas: mayo de 2027<br>51 a 250: enero de 2029 · 11 a 50: enero de 2030${subr(560)}</div>
 <div style="margin-top:70px;display:inline-block;background:#FFE36E;border-radius:70px;padding:8px 50px;white-space:nowrap;font-size:66px">Medir desde hoy</div>
 <div style="font-size:48px;line-height:1.15;margin-top:24px">te deja llegar listo a tu fecha.${subr(440)}</div>
</div>
${rayas(14, 270, '#F06B7A', 0)}${rayas(976, 570, '#F06B7A', 180)}${rayas(14, 790, '#F5C518', 0)}${rayas(976, 960, '#F5C518', 180)}
${firma(true)}`;
// Martes 22/12 · Adivina el dato (calendario del registro por tamaño)
P.dato_tamano = `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 80% 55% at 50% 0%,#1d3a66,${K.bg})"></div>
<div style="position:absolute;left:60px;top:60px;background:${K.o};color:${K.bg};font-weight:800;font-size:26px;letter-spacing:.1em;padding:10px 20px;border-radius:12px">ADIVINA EL DATO</div>
<div class="up" style="position:absolute;left:60px;right:60px;top:170px;font-size:64px">Empresa de <span class="or">80 personas</span>.<br>¿Desde cuándo debe usar el registro electrónico?</div>
${opc('A', 'Mayo<br>2027', 60)}${opc('B', 'Enero<br>2029', 390)}${opc('C', 'Enero<br>2030', 720)}
<div style="position:absolute;left:60px;right:60px;top:1080px;text-align:center;font-size:34px;font-weight:700;color:${K.t}">Responde con A, B o C 👇 · la respuesta va al final del post</div>
${firma()}`;
// Miércoles 23/12 · Comparativa: qué cambia el 1 de enero y qué tiene calendario
const ya52 = [['🕐', 'Semana diurna de 46 h', 'para todas las empresas, desde el 1/01/2027'], ['⏱️', 'Topes de horas extra', 'máx. 4 h al día, 4 días; 9 h dobles a la semana'], ['🛑', 'Máximo 12 h al día', 'jornada + extra (art. 68)'], ['🌙', 'Mixta y nocturna', 'siguen en 45 h y 42 h en 2027']];
const cal52 = [['🏢', '251 o más personas', 'registro desde el 1/05/2027'], ['🏬', '51 a 250 personas', 'registro desde el 1/01/2029'], ['🏪', '11 a 50 personas', 'registro desde el 1/01/2030'], ['🧑‍🔧', '1 a 10 personas', 'exentas (pueden hacerlo voluntariamente)']];
P.info_enero = `<div class="up" style="position:absolute;left:60px;right:60px;top:60px;font-size:58px;text-align:center">Enero 2027:<br><span class="or" style="font-size:80px">¿qué te toca?</span></div>
<div style="position:absolute;left:60px;right:60px;top:330px;text-align:center;font-size:30px;color:${K.s};line-height:1.35">Las reglas de la STPS salieron en el DOF el 16/12/2026.<br>El registro va por tamaño. La jornada, no.</div>
<div style="position:absolute;left:180px;right:180px;top:440px;height:3px;background:${K.o}"></div>
<div class="up" style="position:absolute;left:60px;top:480px;font-size:30px"><span class="ac">✓ Para todos en enero</span></div>
<div class="up" style="position:absolute;left:570px;top:480px;font-size:30px"><span class="or">📅 Registro por tamaño</span></div>
${col(ya52, K.t, 60)}${col(cal52, K.o, 570)}
<div style="position:absolute;left:540px;top:490px;width:2px;height:640px;background:rgba(255,255,255,.15)"></div>
${firma()}`;
// Jueves 24/12 · Jueves de realidad con humor (la jornada sí llega en enero)
P.humor_2029 = `<div style="position:absolute;inset:0;background:#fff"></div>
<div style="position:absolute;left:60px;right:60px;top:60px;color:#0F1E36;font-size:42px;font-weight:600;line-height:1.38">
— Dirección: El registro nos toca hasta 2029. Relájate.<br>— RRHH: ¿Y la semana de 46 horas?<br>— Dirección: ¿Esa también es en 2029?<br>— RRHH: Es el 1 de enero.</div>
<div style="position:absolute;left:60px;right:60px;top:440px;bottom:150px;border-radius:24px;overflow:hidden;background:linear-gradient(160deg,#BDF3EE,#2EC4B6)">
 <div style="position:absolute;left:0;right:0;top:70px;text-align:center;font-size:430px;line-height:1">😶</div>
 <div style="position:absolute;left:40px;bottom:40px;font-size:58px;font-weight:800;color:#fff;-webkit-text-stroke:8px #0F1E36;paint-order:stroke fill">Dirección el 2 de enero:</div></div>
${firma(true)}`;
// Viernes 25/12 · Nota a mano: para el 4 de enero
P.nota_enero = `<style>${MANO}</style><div style="position:absolute;inset:0;background:#EFE9DD"></div>
<div style="position:absolute;left:40px;top:50px;width:1040px;height:1300px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.18);transform:rotate(-2.2deg);transform-origin:0 0">
 <div style="position:absolute;left:60px;right:60px;top:70px;height:120px;border:2px solid #9a9488;display:flex">
  <div style="width:220px;border-right:2px solid #9a9488;display:grid;place-items:center;font-size:30px;letter-spacing:.14em;color:#6d675c">ASUNTO:</div>
  <div style="flex:1;display:flex;align-items:center;padding-left:34px;font-family:Mano;font-size:56px;color:#1d2433">${hl('PARA EL 4 DE ENERO')}</div></div>
 <div style="position:absolute;left:60px;right:60px;top:190px;bottom:60px;border:2px solid #9a9488;border-top:0"></div>
 <div style="position:absolute;left:100px;right:90px;top:240px;font-family:Mano;color:#1d2433;font-size:58px;line-height:1.28">
  Hoy toca descansar.<br>${hl('El lunes 4, tres preguntas:', '#F7A1AC')}
  <div style="margin-top:44px;font-size:48px;line-height:1.25">
   <div>${flecha}${hl('¿Tu turno diurno suma 46 h?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Lo que pase de ahí ya es tiempo extra.</div></div>
   <div>${flecha}${hl('¿Cuántas personas tienes?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Eso define cuándo te toca el registro.</div></div>
   <div>${flecha}${hl('¿Las extra caben en 4 días?')}<div style="font-size:36px;margin:4px 0 22px 58px;color:#3a4152">Máximo 4 h al día, máximo 4 días.</div></div>
  </div>
  <div style="margin-top:40px;font-size:54px">Feliz Navidad 🎄</div></div>
 <div style="position:absolute;right:110px;bottom:110px;font-family:Mano;font-size:46px;color:#1d2433;padding:14px 34px;border:3px solid #F06B7A;border-radius:50%;transform:rotate(-6deg)">Dr. Garibaldi Corona</div>
</div>`;

(async () => {
  const OUT = path.join(D, 'out2'); fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  for (const [n, body] of Object.entries(P)) {
    if (process.argv[2] && n !== process.argv[2]) continue;
    await pg.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${MCSS}</style></head><body><div class="f">${body}</div></body></html>`);
    await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(150);
    await pg.screenshot({ path: path.join(OUT, n + '.jpg'), type: 'jpeg', quality: 90 }); console.log('ok', n);
  }
  await b.close();
})();
