// Innova-Tec México v2: estilo anuncio de producto (titulares fuertes, tarjetas de app) e infografía útil.
// Uso: node innovatec/render2.js
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const R = path.resolve(__dirname, '..'), U = p => 'file://' + path.join(R, p);
const NV = '#1D2443', AZ = '#3981C3', AZO = '#1D2443', AM = '#EC6544', GR = '#F2F3F6', TX = '#1D2443';
const head = (w, h, bg) => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:NU;font-weight:900;src:url(${U('marca_personal/nunito_900.woff2')}) format('woff2')}
${[400,500,600,700,800].map(w=>`@font-face{font-family:IT;font-weight:${w};src:url(${U('plantillas/fonts_it_'+w+'.ttf')})}`).join('')}
*{margin:0;padding:0;box-sizing:border-box}
body{width:${w}px;height:${h}px;overflow:hidden;font-family:IT,sans-serif;background:${bg};color:${TX};position:relative}
.h{font-family:NU;font-weight:900;letter-spacing:-.015em;line-height:1.02}
.flecha{position:absolute;right:70px;top:70px;width:76px;height:76px;border-radius:50%;background:${AZ};display:grid;place-items:center}
.marca{position:absolute;left:80px;bottom:70px;font-family:NU;font-weight:900;font-size:40px;color:${AZO};letter-spacing:.01em}
.marca span{color:${AZ};}
.marca small{display:block;font-family:IT;font-weight:500;font-size:18px;color:#555;letter-spacing:0;margin-top:4px}
.card{background:#fff;border-radius:22px;box-shadow:0 10px 30px rgba(0,0,0,.08);padding:22px}
.btn{background:${AM};color:#fff;border-radius:10px;text-align:center;font-weight:700;font-size:17px;padding:10px;margin-top:14px}
.tel{width:430px;height:860px;border-radius:58px;background:#111;padding:16px;box-shadow:0 30px 60px rgba(0,0,0,.25)}
.pant{width:100%;height:100%;border-radius:44px;background:#fff;overflow:hidden;position:relative}
.bar{height:96px;padding:46px 26px 0;font-weight:700;font-size:22px;color:#fff}
</style></head><body>`;
const flecha = `<div class="flecha"><svg width="38" height="38" viewBox="0 0 38 38"><path d="M8 19h20M20 10l9 9-9 9" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`;
const marca = `<div class="marca" style="display:flex;align-items:center;gap:18px"><img src="${U('innovatec/logo.png')}" style="height:84px"><div>INNOVA-TEC <span>MÉXICO</span><small>Innova-Tec Industrial y Comercial de México, S.A. de C.V.</small></div></div>`;
const checadas = [['Ana R.','08:01','Entrada','#1E9A0B'],['Luis M.','08:04','Entrada','#1E9A0B'],['Karla P.','08:17','Retardo','#E08A00'],['Jorge S.','14:00','Comida','#0057D9'],['Ana R.','17:02','Salida','#555']];
const ui_check = (n=5, f=20) => checadas.slice(0,n).map(([a,h,t,c])=>`<div style="display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid #eee;font-size:${f}px"><div style="display:flex;align-items:center;gap:12px"><div style="width:${f*1.8}px;height:${f*1.8}px;border-radius:50%;background:#E6EEF9;display:grid;place-items:center;font-weight:700;color:${AZ};font-size:${f*.8}px">${a[0]}</div><div><b>${a}</b><div style="font-size:${f*.75}px;color:#888">📍 Sucursal Centro</div></div></div><div style="text-align:right"><b>${h}</b><div style="font-size:${f*.75}px;color:${c};font-weight:700">${t}</div></div></div>`).join('');
const chat = [['in','Hola, ¿tienen servicio a domicilio?'],['out','¡Hola! Sí, de 9:00 a 21:00. ¿A qué colonia sería?'],['in','Lomas, ¿cuánto tarda?'],['out','Entre 30 y 40 min. Te paso con Mariana para confirmar tu pedido. 🙌']];
const ui_chat = (f=20) => chat.map(([d,t])=>`<div style="display:flex;justify-content:${d=='in'?'flex-start':'flex-end'};margin:10px 0"><div style="max-width:78%;background:${d=='in'?'#fff':'#D9FDD3'};border-radius:14px;padding:10px 14px;font-size:${f}px;line-height:1.35;box-shadow:0 1px 1px rgba(0,0,0,.08)">${t}</div></div>`).join('');

const S = {};
S['c1'] = () => head(1080,1350,GR) + flecha + `
<div style="position:absolute;left:80px;top:150px;right:80px">
<div class="h" style="font-size:96px;color:${NV}">¿Un sistema para la asistencia y <span style=\"color:${AM}\">otro para WhatsApp?</span></div>
<div class="h" style="font-size:50px;margin-top:28px">Conoce las soluciones de Innova-Tec México</div></div>
<div style="position:absolute;left:80px;right:80px;top:700px;background:${AZ};border-radius:32px;padding:36px;display:grid;grid-template-columns:1fr 1fr;gap:28px">
<div class="card"><div style="font-weight:800;font-size:26px">CheckONOFF</div><div style="font-size:16px;color:#666;margin-bottom:6px">Asistencia y prenómina</div>${ui_check(3,17)}<div class="btn">Ver cómo funciona</div></div>
<div class="card" style="background:#EFEAE2"><div style="font-weight:800;font-size:26px">Dieloxia</div><div style="font-size:16px;color:#666;margin-bottom:6px">WhatsApp con IA</div>${ui_chat(16).split('</div></div>').slice(0,3).join('</div></div>')}</div></div><div class="btn" style="margin-top:6px">Ver cómo funciona</div></div>
</div>` + marca + `</body></html>`;
S['c2'] = () => head(1080,1350,GR) + flecha + `
<div style="position:absolute;left:80px;top:150px;width:470px">
<div class="h" style="font-size:84px;color:${NV}">Asistencia y prenómina en <span style=\"color:${AM}\">una sola app.</span></div>
<div class="h" style="font-size:40px;margin-top:30px;line-height:1.15">Checadas con foto y ubicación. Retardos y horas extra calculados solos.</div>
<div style="margin-top:36px;display:inline-block;background:${AZ};color:#fff;font-weight:800;font-size:28px;padding:14px 26px;border-radius:14px">CheckONOFF</div></div>
<div style="position:absolute;right:70px;top:240px"><div class="tel"><div class="pant"><div class="bar" style="background:#1E9A0B">Checadas de hoy</div><div style="padding:6px 22px">${ui_check(5,20)}
<div style="margin-top:22px;background:#F4F7F4;border-radius:16px;padding:16px;font-size:19px"><b>Resumen</b><div style="display:flex;justify-content:space-between;margin-top:8px"><span>Presentes</span><b>42</b></div><div style="display:flex;justify-content:space-between"><span>Retardos</span><b style="color:#E08A00">3</b></div><div style="display:flex;justify-content:space-between"><span>Horas extra</span><b>6.5 h</b></div></div></div></div></div></div></body></html>`;
S['c3'] = () => head(1080,1350,GR) + flecha + `
<div style="position:absolute;left:80px;top:150px;width:470px">
<div class="h" style="font-size:84px;color:${NV}">Tu WhatsApp responde <span style=\"color:${AM}\">las 24 horas.</span></div>
<div class="h" style="font-size:40px;margin-top:30px;line-height:1.15">La IA contesta lo frecuente y pasa a tu equipo lo que necesita una persona.</div>
<div style="margin-top:36px;display:inline-block;background:${AZ};color:#fff;font-weight:800;font-size:28px;padding:14px 26px;border-radius:14px">Dieloxia</div></div>
<div style="position:absolute;right:70px;top:240px"><div class="tel"><div class="pant" style="background:#EFEAE2"><div class="bar" style="background:#075E54">Cliente nuevo</div><div style="padding:10px 18px">${ui_chat(20)}
<div style="text-align:center;margin-top:16px"><span style="background:#fff;border-radius:10px;padding:8px 14px;font-size:16px;color:#555">Mariana tomó la conversación</span></div></div></div></div></div></body></html>`;
S['c4'] = () => head(1080,1350,NV) + `
<div style="position:absolute;left:80px;right:80px;top:180px;color:#fff">
<div class="h" style="font-size:100px">Software hecho en México, para empresas mexicanas.</div>
<div style="font-size:36px;font-weight:500;margin-top:40px;line-height:1.4;opacity:.92">Innova-Tec México desarrolla y comercializa CheckONOFF y Dieloxia.</div>
<div style="margin-top:70px;display:grid;gap:22px;font-size:34px;font-weight:700">
<div style="background:rgba(255,255,255,.12);border-radius:18px;padding:24px 30px">checkonoff.mx</div>
<div style="background:rgba(255,255,255,.12);border-radius:18px;padding:24px 30px">dieloxia.com</div>
<div style="background:${AM};color:#fff;border-radius:18px;padding:24px 30px">WhatsApp +52 33 3021 3199</div></div></div>
<div class="marca" style="color:#fff;display:flex;align-items:center;gap:18px"><div style="background:#fff;border-radius:18px;padding:8px"><img src="${U('innovatec/logo.png')}" style="height:70px;display:block"></div><div>INNOVA-TEC <span style="color:${AM}">MÉXICO</span><small style="color:rgba(255,255,255,.75)">Innova-Tec Industrial y Comercial de México, S.A. de C.V.</small></div></div></body></html>`;

// Infografía vertical (estilo guía práctica)
const fila = (a,s,d,t,hl) => `<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;padding:14px 22px;font-size:28px;${hl?'background:'+AM+';font-weight:800;border-radius:10px':'border-bottom:1px solid rgba(255,255,255,.2)'}"><span>${a}</span><span>$${s}</span><span>$${d}</span><span>$${t}</span></div>`;
const punto = (n,t,d) => `<div style="display:flex;gap:24px;background:rgba(57,129,195,.22);border:2px solid rgba(57,129,195,.7);border-radius:22px;padding:26px 28px;margin-bottom:20px"><div style="flex:none;width:62px;height:62px;border-radius:50%;background:${AM};color:#fff;font-family:NU;font-weight:900;font-size:34px;display:grid;place-items:center">${n}</div><div><div style="font-weight:800;font-size:31px">${t}</div><div style="font-size:23px;line-height:1.4;opacity:.9;margin-top:6px">${d}</div></div></div>`;
S['info'] = () => head(1080,1920,NV) + `
<div style="position:absolute;inset:0;padding:70px 70px;color:#fff">
<div style="display:inline-block;background:${AM};color:#fff;font-weight:800;font-size:24px;letter-spacing:.08em;padding:10px 22px;border-radius:30px">REFORMA 40 HORAS · GUÍA PRÁCTICA</div>
<div class="h" style="font-size:86px;margin-top:30px">¿Cuánto te costará la <span style="color:${AM}">hora extra</span>?</div>
<div style="font-size:28px;line-height:1.4;margin-top:22px;opacity:.95">La jornada baja de 48 a 40 horas entre 2026 y 2030. Con el mismo salario, cada hora vale más.</div>
<div style="font-weight:800;font-size:34px;margin:40px 0 20px;text-align:center">Revisa estos 4 puntos:</div>
${punto(1,'Tope de horas dobles','Hasta 4 h al día y máx. 4 días. Tope semanal: 9 h (2026-2027) que sube a 12 h en 2030.')}
${punto(2,'Horas triples','Las que pasan del tope se pagan al triple, y ahora hay un máximo de 4 por semana.')}
${punto(3,'Máximo 12 h al día','Jornada ordinaria + tiempo extra no pueden pasar de 12 h diarias.')}
${punto(4,'Registro electrónico','Desde el 01/01/2027 aplican sus reglas (art. 132 fr. XXXIV LFT).')}
<div class="h" style="font-size:46px;margin:34px 0 16px;color:${AM}">Veámoslo con un ejemplo</div>
<div style="font-size:24px;opacity:.95;margin-bottom:12px">Salario diario de $400. Hora simple = salario ÷ (horas de la semana ÷ 6):</div>
<div style="background:rgba(57,129,195,.25);border-radius:18px;padding:10px 0;color:#fff">
<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;padding:12px 22px;font-size:22px;font-weight:700;opacity:.8"><span>Año</span><span>Simple</span><span>Doble</span><span>Triple</span></div>
${fila(2026,'50.00','100.00','150.00')}${fila(2027,'52.22','104.44','156.66')}${fila(2028,'54.57','109.14','163.71')}${fila(2029,'57.14','114.29','171.43')}<div style="color:#fff">${fila(2030,'59.97','119.94','179.91',1)}</div></div>
<div style="font-size:19px;opacity:.8;margin-top:14px;line-height:1.35">Ejemplo con un método de cálculo que reparte la semana en 6 días. Define el criterio de tu empresa con tu contador o abogado.</div>
<div style="position:absolute;left:70px;right:70px;bottom:60px;border-top:2px solid rgba(255,255,255,.35);padding-top:24px;display:flex;justify-content:space-between;align-items:flex-end">
<div style="display:flex;align-items:center;gap:16px"><div style="background:#fff;border-radius:16px;padding:6px"><img src="${U('innovatec/logo.png')}" style="height:64px;display:block"></div><div class="h" style="font-size:38px">INNOVA-TEC <span style="color:${AM}">MÉXICO</span><div style="font-family:IT;font-weight:500;font-size:17px;opacity:.8;margin-top:4px;letter-spacing:0">Innova-Tec Industrial y Comercial de México, S.A. de C.V.</div></div></div>
<div style="font-size:20px;font-weight:600;opacity:.9;text-align:right">Fuente: DOF 01/05/2026<br>arts. 66, 68 y 132 LFT</div></div></div></body></html>`;

const chats = [['Restaurante Lomas','¿Tienen mesa para 6 hoy?','IA','#3981C3'],['Ferretería Centro','Quiero cotizar 40 tornillos','IA','#3981C3'],['Cliente nuevo','Necesito hablar con alguien','Persona','#EC6544'],['Clínica Norte','¿A qué hora abren mañana?','IA','#3981C3'],['Pedido #418','¿Ya salió mi pedido?','IA','#3981C3']];
S['w47a'] = () => head(1080,1350,GR) + `
<div style="position:absolute;left:80px;top:150px;width:470px">
<div class="h" style="font-size:80px;color:${NV}">¿Cuántos clientes se quedan <span style="color:${AM}">sin respuesta?</span></div>
<div class="h" style="font-size:38px;margin-top:30px;line-height:1.18">Dieloxia contesta tu WhatsApp en segundos, de día y de noche.</div>
<div style="font-size:28px;line-height:1.4;margin-top:26px;color:#3a4160">Cuando un cliente necesita a una persona, te avisa y alguien de tu equipo toma la conversación.</div>
<div style="margin-top:34px;display:inline-block;background:${AZ};color:#fff;font-weight:800;font-size:28px;padding:14px 26px;border-radius:14px">Dieloxia</div></div>
<div style="position:absolute;right:70px;top:150px"><div class="tel"><div class="pant"><div class="bar" style="background:#075E54">Chats de hoy</div>
<div style="padding:8px 20px">${chats.map(([n,m,q,c])=>`<div style="display:flex;justify-content:space-between;align-items:center;padding:16px 0;border-bottom:1px solid #eee"><div style="display:flex;gap:12px;align-items:center"><div style="width:44px;height:44px;border-radius:50%;background:#E6EEF6;display:grid;place-items:center;font-weight:800;color:${NV}">${n[0]}</div><div><div style="font-weight:700;font-size:19px">${n}</div><div style="font-size:16px;color:#777;margin-top:2px">${m}</div></div></div><div style="font-size:13px;font-weight:800;color:#fff;background:${c};border-radius:8px;padding:5px 8px;white-space:nowrap">${q=='IA'?'Respondido':'Te necesita'}</div></div>`).join('')}
<div style="margin-top:20px;background:#F3F6FA;border-radius:16px;padding:16px;font-size:18px"><div style="display:flex;justify-content:space-between"><span>Respondidos por IA</span><b>4</b></div><div style="display:flex;justify-content:space-between;margin-top:6px"><span>Pasados a tu equipo</span><b style="color:${AM}">1</b></div><div style="display:flex;justify-content:space-between;margin-top:6px"><span>Sin respuesta</span><b>0</b></div></div></div></div></div></div>` + marca + `</body></html>`;
const ck = (t) => `<div style="display:flex;gap:18px;align-items:flex-start;margin-bottom:16px;font-size:26px;line-height:1.35"><div style="flex:none;width:38px;height:38px;border:3px solid ${AM};border-radius:8px;margin-top:2px"></div><div>${t}</div></div>`;
S['w47b'] = () => head(1080,1920,NV) + `
<div style="position:absolute;inset:0;padding:70px;color:#fff">
<div style="display:inline-block;background:${AM};color:#fff;font-weight:800;font-size:24px;letter-spacing:.08em;padding:10px 22px;border-radius:30px">REFORMA LABORAL · DESDE 2027</div>
<div class="h" style="font-size:80px;margin-top:30px">Registro electrónico de jornada: <span style="color:${AM}">lo que pide la ley</span></div>
<div style="font-size:28px;line-height:1.4;margin-top:22px;opacity:.95">El art. 132 fr. XXXIV de la LFT agrega una nueva obligación para todas las empresas.</div>
<div style="font-weight:800;font-size:34px;margin:40px 0 20px;text-align:center">Lo que dice la ley:</div>
${punto(1,'Registrar por medios electrónicos','El inicio y el fin de la jornada de cada trabajador.')}
${punto(2,'Entregarlo a la autoridad','Cuando la autoridad laboral lo solicite.')}
${punto(3,'Prueba plena','Si el mecanismo se acordó con el trabajador, el registro hace prueba plena.')}
${punto(4,'Multa por no cumplir','De 250 a 5,000 UMA (art. 994 fr. IV Bis LFT).')}
<div class="h" style="font-size:44px;margin:30px 0 22px;color:${AM}">Checklist rápido para tu empresa</div>
<div style="background:rgba(57,129,195,.25);border-radius:22px;padding:30px 30px 16px">
${ck('¿Queda registrada la entrada y la salida de <b>cada persona, cada día</b>?')}
${ck('¿Es <b>electrónico</b>? (la libreta en papel no cumple)')}
${ck('¿Las correcciones <b>dejan rastro</b> de quién las hizo?')}
${ck('¿Puedes <b>entregar el registro</b> en minutos si te lo piden?')}
${ck('¿El mecanismo está <b>acordado</b> con tus trabajadores?')}
</div>
<div style="position:absolute;left:70px;right:70px;bottom:60px;border-top:2px solid rgba(255,255,255,.35);padding-top:24px;display:flex;justify-content:space-between;align-items:flex-end">
<div style="display:flex;align-items:center;gap:16px"><div style="background:#fff;border-radius:16px;padding:6px"><img src="${U('innovatec/logo.png')}" style="height:64px;display:block"></div><div class="h" style="font-size:38px">INNOVA-TEC <span style="color:${AM}">MÉXICO</span><div style="font-family:IT;font-weight:500;font-size:17px;opacity:.8;margin-top:4px;letter-spacing:0">Innova-Tec Industrial y Comercial de México, S.A. de C.V.</div></div></div>
<div style="font-size:20px;font-weight:600;opacity:.9;text-align:right">Fuente: DOF 01/05/2026<br>arts. 132 y 994 LFT</div></div></div></body></html>`;

const solic = [['Luis M.','Almacén · mar','2 h','Pendiente','#E08A00'],['Pedro R.','Inventario · mié','3 h','Aprobada','#1E9A0B'],['Karla P.','Ventas · mié','1 h','Rechazada','#9AA0AE'],['Ana R.','Producción · jue','2 h','Pendiente','#E08A00']];
S['w49a'] = () => head(1080,1350,GR) + `
<div style="position:absolute;left:80px;top:150px;width:470px">
<div class="h" style="font-size:78px;color:${NV}">Paga solo las horas extra <span style="color:${AM}">que autorizaste.</span></div>
<div class="h" style="font-size:38px;margin-top:30px;line-height:1.18">CheckONOFF detecta las horas extra en las checadas de tu equipo.</div>
<div style="font-size:28px;line-height:1.4;margin-top:26px;color:#3a4160">El jefe aprueba o rechaza cada una, con motivo. A la prenómina solo llega lo aprobado.</div>
<div style="margin-top:34px;display:inline-block;background:${AZ};color:#fff;font-weight:800;font-size:28px;padding:14px 26px;border-radius:14px">CheckONOFF</div></div>
<div style="position:absolute;right:70px;top:150px"><div class="tel"><div class="pant"><div class="bar" style="background:#1E9A0B">Horas extra · semana</div>
<div style="padding:8px 20px">${solic.map(([n,a,h,e,c])=>`<div style="display:flex;justify-content:space-between;align-items:center;padding:16px 0;border-bottom:1px solid #eee"><div style="display:flex;gap:12px;align-items:center"><div style="width:44px;height:44px;border-radius:50%;background:#E6EEF6;display:grid;place-items:center;font-weight:800;color:${NV}">${n[0]}</div><div><div style="font-weight:700;font-size:19px">${n} · ${h}</div><div style="font-size:16px;color:#777;margin-top:2px">${a}</div></div></div><div style="font-size:13px;font-weight:800;color:#fff;background:${c};border-radius:8px;padding:5px 9px">${e}</div></div>`).join('')}
<div style="margin-top:18px;display:grid;grid-template-columns:1fr 1fr;gap:12px"><div class="btn" style="background:#1E9A0B;font-size:18px">✓ Aprobar</div><div class="btn" style="background:#E9ECF1;color:#555;font-size:18px">✕ Rechazar</div></div>
<div style="margin-top:18px;background:#F3F6FA;border-radius:16px;padding:16px;font-size:18px"><div style="display:flex;justify-content:space-between"><span>Aprobadas</span><b>3 h</b></div><div style="display:flex;justify-content:space-between;margin-top:6px"><span>Por revisar</span><b style="color:${AM}">4 h</b></div><div style="display:flex;justify-content:space-between;margin-top:6px"><span>Rechazadas (no se pagan)</span><b>1 h</b></div></div></div></div></div></div>` + marca + `</body></html>`;
const celda = (v, on) => `<div style="text-align:center;padding:16px 0;font-size:30px;font-weight:800;${on?`background:${AM};color:#fff;border-radius:10px`:''}">${v}</div>`;
S['w49b'] = () => head(1080,1920,NV) + `
<div style="position:absolute;inset:0;padding:70px;color:#fff">
<div style="display:inline-block;background:${AM};color:#fff;font-weight:800;font-size:24px;letter-spacing:.08em;padding:10px 22px;border-radius:30px">REFORMA 40 HORAS · GUÍA PRÁCTICA</div>
<div class="h" style="font-size:80px;margin-top:30px">¿Cuándo le toca <span style="color:${AM}">a cada turno?</span></div>
<div style="font-size:28px;line-height:1.4;margin-top:22px;opacity:.95">El tope semanal baja de 48 a 40 horas entre 2026 y 2030. Pero no todos los turnos lo sienten el mismo año.</div>
<div style="font-weight:800;font-size:34px;margin:40px 0 20px;text-align:center">Lo que dice la ley:</div>
${punto(1,'Máximos diarios (art. 61)','Diurna 8 h · mixta 7.5 h · nocturna 7 h.')}
${punto(2,'Tope semanal (art. 59)','48 h en 2026, 46 en 2027, 44 en 2028, 42 en 2029 y 40 en 2030.')}
${punto(3,'El tope "muerde" cuando es menor','que 6 días × el máximo diario de cada turno.')}
<div class="h" style="font-size:44px;margin:30px 0 18px;color:${AM}">Horas a la semana, por turno</div>
<div style="background:rgba(57,129,195,.25);border-radius:22px;padding:14px 22px">
<div style="display:grid;grid-template-columns:1.1fr 1fr 1fr 1fr;font-size:22px;font-weight:700;opacity:.8;text-align:center;padding:10px 0"><span style="text-align:left">Año</span><span>Diurna</span><span>Mixta</span><span>Nocturna</span></div>
${[[2026,48,45,42,[]],[2027,46,45,42,[1]],[2028,44,44,42,[1,2]],[2029,42,42,42,[1,2]],[2030,40,40,40,[1,2,3]]].map(([a,d,m,n,on],i)=>`<div style="display:grid;grid-template-columns:1.1fr 1fr 1fr 1fr;gap:8px;border-top:1px solid rgba(255,255,255,.15)"><div style="padding:16px 0;font-size:30px;font-weight:800">${a}</div>${celda(d,i>0&&on.includes(1)&&[1,2,3,4].includes(i))}${celda(m,i>=2&&on.includes(2))}${celda(n,i==4)}</div>`).join('')}</div>
<div style="font-size:24px;line-height:1.4;margin-top:18px;opacity:.95"><b style="color:${AM}">En naranja:</b> el año en que el tope semanal ya le baja las horas a ese turno. Diurna desde 2027, mixta desde 2028, nocturna hasta 2030.</div>
<div style="position:absolute;left:70px;right:70px;bottom:60px;border-top:2px solid rgba(255,255,255,.35);padding-top:24px;display:flex;justify-content:space-between;align-items:flex-end">
<div style="display:flex;align-items:center;gap:16px"><div style="background:#fff;border-radius:16px;padding:6px"><img src="${U('innovatec/logo.png')}" style="height:64px;display:block"></div><div class="h" style="font-size:38px">INNOVA-TEC <span style="color:${AM}">MÉXICO</span><div style="font-family:IT;font-weight:500;font-size:17px;opacity:.8;margin-top:4px;letter-spacing:0">Innova-Tec Industrial y Comercial de México, S.A. de C.V.</div></div></div>
<div style="font-size:20px;font-weight:600;opacity:.9;text-align:right">Fuente: DOF 01/05/2026<br>arts. 59, 60 y 61 LFT</div></div></div></body></html>`;

// ---------- Semana 51 ----------
const chats51 = [['Pastelería Centro','¿Todavía reciben pedidos para el 24?','IA','#3981C3'],['Taller Norte','¿Abren el 26 de diciembre?','IA','#3981C3'],['Cliente nuevo','Quiero una cotización grande','Persona','#EC6544'],['Hotel Plaza','¿Hay habitaciones para el 31?','IA','#3981C3'],['Pedido #522','¿Ya salió mi pedido?','IA','#3981C3']];
S['w51a'] = () => head(1080,1350,GR) + `
<div style="position:absolute;left:80px;top:150px;width:470px">
<div class="h" style="font-size:80px;color:${NV}">Tu equipo se va de vacaciones. <span style="color:${AM}">Tu WhatsApp, no.</span></div>
<div class="h" style="font-size:38px;margin-top:30px;line-height:1.18">Dieloxia contesta tu WhatsApp en segundos, de día y de noche.</div>
<div style="font-size:28px;line-height:1.4;margin-top:26px;color:#3a4160">Cuando un cliente necesita a una persona, te avisa y alguien de tu equipo toma la conversación.</div>
<div style="margin-top:34px;display:inline-block;background:${AZ};color:#fff;font-weight:800;font-size:28px;padding:14px 26px;border-radius:14px">Dieloxia</div></div>
<div style="position:absolute;right:70px;top:150px"><div class="tel"><div class="pant"><div class="bar" style="background:#075E54">Chats · 24 de diciembre</div>
<div style="padding:8px 20px">${chats51.map(([n,m,q,c])=>`<div style="display:flex;justify-content:space-between;align-items:center;padding:16px 0;border-bottom:1px solid #eee"><div style="display:flex;gap:12px;align-items:center"><div style="width:44px;height:44px;border-radius:50%;background:#E6EEF6;display:grid;place-items:center;font-weight:800;color:${NV}">${n[0]}</div><div><div style="font-weight:800;font-size:18px">${n}</div><div style="font-size:15px;color:#666;max-width:220px">${m}</div></div></div><div style="font-size:14px;font-weight:800;color:#fff;background:${c};border-radius:20px;padding:6px 12px">${q}</div></div>`).join('')}
<div style="margin-top:20px;background:#F3F6FA;border-radius:16px;padding:16px;font-size:18px"><div style="display:flex;justify-content:space-between"><span>Respondidos por IA</span><b>4</b></div><div style="display:flex;justify-content:space-between;margin-top:6px"><span>Pasados a tu equipo</span><b style="color:${AM}">1</b></div></div></div></div></div></div>
<div style="position:absolute;left:80px;right:80px;bottom:190px;font-size:26px;color:#3a4160">Escríbenos al WhatsApp <b style="color:${NV}">+52 33 3021 3199</b></div>` + marca + `</body></html>`;
const turno = (n,h,noc,tipo,max,on) => `<div style="display:grid;grid-template-columns:1.2fr 1.3fr 1fr 1.2fr;gap:8px;align-items:center;border-top:1px solid rgba(255,255,255,.15);padding:18px 0;font-size:26px"><div style="font-weight:800">${n}</div><div>${h}</div><div style="text-align:center">${noc}</div><div style="text-align:center;font-weight:800;${on?`background:${AM};border-radius:10px;padding:8px 0`:''}">${tipo}<div style="font-size:18px;font-weight:600;opacity:.9">máx. ${max}</div></div></div>`;
S['w51b'] = () => head(1080,1920,NV) + `
<div style="position:absolute;inset:0;padding:70px;color:#fff">
<div style="display:inline-block;background:${AM};color:#fff;font-weight:800;font-size:24px;letter-spacing:.08em;padding:10px 22px;border-radius:30px">GUÍA PRÁCTICA · TIPOS DE JORNADA</div>
<div class="h" style="font-size:80px;margin-top:30px">¿Tu turno es <span style="color:${AM}">mixto o nocturno?</span></div>
<div style="font-size:28px;line-height:1.4;margin-top:22px;opacity:.95">De eso depende cuántas horas ordinarias caben en el día, y desde cuándo hay horas extra.</div>
<div style="font-weight:800;font-size:34px;margin:40px 0 20px;text-align:center">Lo que dice la ley:</div>
${punto(1,'Diurna: de 6:00 a 20:00','Máximo 8 horas al día (arts. 60 y 61).')}
${punto(2,'Nocturna: de 20:00 a 6:00','Máximo 7 horas al día.')}
${punto(3,'Mixta: abarca las dos','Con menos de 3.5 h nocturnas; si son 3.5 h o más, ya es nocturna. Máximo 7.5 h.')}
<div class="h" style="font-size:44px;margin:30px 0 18px;color:${AM}">Tres turnos de ejemplo</div>
<div style="background:rgba(57,129,195,.25);border-radius:22px;padding:14px 22px">
<div style="display:grid;grid-template-columns:1.2fr 1.3fr 1fr 1.2fr;gap:8px;font-size:22px;font-weight:700;opacity:.8;padding:10px 0"><span>Turno</span><span>Horario</span><span style="text-align:center">Horas noct.</span><span style="text-align:center">Jornada</span></div>
${turno('Mañana','7:00 – 15:00','0 h','Diurna','8 h',false)}
${turno('Tarde','14:00 – 21:30','1.5 h','Mixta','7.5 h',false)}
${turno('Tarde-noche','16:00 – 23:30','3.5 h','Nocturna','7 h',true)}</div>
<div style="font-size:24px;line-height:1.4;margin-top:18px;opacity:.95"><b style="color:${AM}">En naranja:</b> parece mixto, pero con 3.5 h nocturnas es nocturno. Sus 7.5 h ya traen media hora extra cada día.</div>
<div style="position:absolute;left:70px;right:70px;bottom:60px;border-top:2px solid rgba(255,255,255,.35);padding-top:24px;display:flex;justify-content:space-between;align-items:flex-end">
<div style="display:flex;align-items:center;gap:16px"><div style="background:#fff;border-radius:16px;padding:6px"><img src="${U('innovatec/logo.png')}" style="height:64px;display:block"></div><div class="h" style="font-size:38px">INNOVA-TEC <span style="color:${AM}">MÉXICO</span><div style="font-family:IT;font-weight:600;font-size:20px;margin-top:6px;opacity:.9">WhatsApp +52 33 3021 3199</div></div></div>
<div style="font-size:20px;font-weight:600;opacity:.9;text-align:right">Fuente: DOF 01/05/2026<br>arts. 60 y 61 LFT</div></div></div></body></html>`;

// ---------- Semana 52 ----------
const sem52 = [['Ana R.','45.5 h','#1E9A0B','✓'],['Luis M.','46 h','#1E9A0B','✓'],['Karla P.','48 h','#EC6544','+2 h'],['Jorge S.','44 h','#1E9A0B','✓'],['Pedro V.','47.5 h','#EC6544','+1.5 h']];
S['w52a'] = () => head(1080,1350,GR) + `
<div style="position:absolute;left:80px;top:150px;width:470px">
<div class="h" style="font-size:80px;color:${NV}">En enero la semana baja a <span style="color:${AM}">46 horas.</span></div>
<div class="h" style="font-size:38px;margin-top:30px;line-height:1.18">CheckONOFF te muestra quién pasa del tope, persona por persona.</div>
<div style="font-size:28px;line-height:1.4;margin-top:26px;color:#3a4160">Aplica a todas las empresas desde el 1 de enero de 2027, sin importar su tamaño.</div>
<div style="margin-top:34px;display:inline-block;background:${AZ};color:#fff;font-weight:800;font-size:28px;padding:14px 26px;border-radius:14px">CheckONOFF</div></div>
<div style="position:absolute;right:70px;top:150px"><div class="tel"><div class="pant"><div class="bar" style="background:#1E9A0B">Semana 1 · enero 2027</div>
<div style="padding:8px 20px">${sem52.map(([n,h,c,e])=>`<div style="display:flex;justify-content:space-between;align-items:center;padding:16px 0;border-bottom:1px solid #eee"><div style="display:flex;gap:12px;align-items:center"><div style="width:44px;height:44px;border-radius:50%;background:#E6EEF6;display:grid;place-items:center;font-weight:800;color:${NV}">${n[0]}</div><div><div style="font-weight:800;font-size:18px">${n}</div><div style="font-size:15px;color:#666">Turno diurno · ${h}</div></div></div><div style="font-size:14px;font-weight:800;color:#fff;background:${c};border-radius:20px;padding:6px 12px">${e}</div></div>`).join('')}
<div style="margin-top:20px;background:#FDEEE9;border-radius:16px;padding:16px;font-size:18px;color:${AM};font-weight:700">⚠️ 2 personas pasan de 46 h: esas horas ya son extra</div></div></div></div></div>
<div style="position:absolute;left:80px;right:80px;bottom:190px;font-size:26px;color:#3a4160">Escríbenos al WhatsApp <b style="color:${NV}">+52 33 3021 3199</b></div>` + marca + `</body></html>`;
const tam52 = (a,b,c,on) => `<div style="display:grid;grid-template-columns:1fr 1.3fr 1.1fr;gap:8px;align-items:center;border-top:1px solid rgba(255,255,255,.15);padding:20px 0;font-size:28px"><div style="font-weight:800">${a}</div><div>${b}</div><div style="text-align:center;font-weight:800;${on?`background:${AM};border-radius:10px;padding:8px 0`:''}">${c}</div></div>`;
S['w52b'] = () => head(1080,1920,NV) + `
<div style="position:absolute;inset:0;padding:70px;color:#fff">
<div style="display:inline-block;background:${AM};color:#fff;font-weight:800;font-size:24px;letter-spacing:.08em;padding:10px 22px;border-radius:30px">GUÍA PRÁCTICA · REGISTRO DE JORNADA</div>
<div class="h" style="font-size:80px;margin-top:30px">¿Cuándo te toca el <span style="color:${AM}">registro electrónico?</span></div>
<div style="font-size:28px;line-height:1.4;margin-top:22px;opacity:.95">La STPS publicó las reglas en el DOF el 16 de diciembre de 2026. Entran en vigor el 1 de enero de 2027, pero la obligación va por tamaño de empresa.</div>
<div style="background:rgba(57,129,195,.25);border-radius:22px;padding:14px 22px;margin-top:36px">
<div style="display:grid;grid-template-columns:1fr 1.3fr 1.1fr;gap:8px;font-size:22px;font-weight:700;opacity:.8;padding:10px 0"><span>Empresa</span><span>Trabajadores</span><span style="text-align:center">Obligatorio desde</span></div>
${tam52('Grande','251 o más','1 may 2027',true)}${tam52('Mediana','51 a 250','1 ene 2029',false)}${tam52('Pequeña','11 a 50','1 ene 2030',false)}${tam52('Micro','1 a 10','Exenta',false)}</div>
<div class="h" style="font-size:44px;margin:44px 0 18px;color:${AM}">Lo que sí aplica a todas en enero</div>
${punto(1,'Semana diurna de 46 horas','Desde el 1 de enero de 2027 (art. 59). Lo que pase de ahí es tiempo extra.')}
${punto(2,'Topes de horas extra','Máximo 4 h al día, en máximo 4 días; hasta 9 h dobles a la semana (arts. 66 y 68).')}
${punto(3,'Máximo 12 horas en un día','Jornada más horas extra, sin excepción (art. 68).')}
<div style="position:absolute;left:70px;right:70px;bottom:60px;border-top:2px solid rgba(255,255,255,.35);padding-top:24px;display:flex;justify-content:space-between;align-items:flex-end">
<div style="display:flex;align-items:center;gap:16px"><div style="background:#fff;border-radius:16px;padding:6px"><img src="${U('innovatec/logo.png')}" style="height:64px;display:block"></div><div class="h" style="font-size:38px">INNOVA-TEC <span style="color:${AM}">MÉXICO</span><div style="font-family:IT;font-weight:600;font-size:20px;margin-top:6px;opacity:.9">WhatsApp +52 33 3021 3199</div></div></div>
<div style="font-size:20px;font-weight:600;opacity:.9;text-align:right">Fuente: STPS, DOF 16/12/2026<br>arts. 59, 66 y 68 LFT</div></div></div></body></html>`;

(async () => {
  const b = await chromium.launch(); const dir = path.join(R,'innovatec','out2'); fs.mkdirSync(dir,{recursive:true});
  for (const k of (process.argv[2]?process.argv.slice(2):Object.keys(S))) {
    const h = (k==='info'||k==='w47b'||k==='w49b'||k==='w51b'||k==='w52b')?1920:1350; const pg = await b.newPage({viewport:{width:1080,height:h}});
    const f=path.join(dir,k+'.html'); fs.writeFileSync(f,S[k]()); await pg.goto('file://'+f,{waitUntil:'load'}); await pg.evaluate(()=>document.fonts.ready); await pg.waitForTimeout(400);
    await pg.screenshot({path:path.join(dir,k+'.jpg'),type:'jpeg',quality:92}); await pg.close(); console.log('ok',k);
  }
  await b.close();
})();
