// Semana 53 (28/12/2026–01/01/2027): carruseles, LinkedIn personal e Innova-Tec.
// Uso: node plantillas/semana53/render_imagenes.js [id…]  → escribe directo en contenido/<cuenta>/<id>/0N.jpg
// Reglas Impeccable: una jerarquía clara, contraste alto, sin emojis como dibujo, sin etiqueta encima del título.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const R = path.resolve(__dirname, '..', '..'), U = p => 'file://' + path.join(R, p);
const V = '#1E9A0B', VO = '#14700A', NV = '#111C3B', ROJO = '#C62828';
const doc = (bg, body, w = 1080, h = 1350) => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Mano;src:url(${U('marca_personal/kalam_700.ttf')})}
@font-face{font-family:NU;font-weight:900;src:url(${U('marca_personal/nunito_900.woff2')}) format('woff2')}
${[400,500,600,700,800].map(x => `@font-face{font-family:IT;font-weight:${x};src:url(${U('plantillas/fonts_it_' + x + '.ttf')})}`).join('')}
*{margin:0;padding:0;box-sizing:border-box}
body{width:${w}px;height:${h}px;overflow:hidden;position:relative;font-family:IT,sans-serif;background:${bg};color:${NV}}
.a{position:absolute}.fx{display:flex;justify-content:space-between;align-items:center}
.t{font-weight:800;letter-spacing:-.035em;line-height:1.02;text-wrap:balance}
.nu{font-family:NU;font-weight:900;letter-spacing:-.02em;line-height:1.05}
.som{box-shadow:0 40px 80px rgba(8,45,4,.35)}
.mono{font-family:'DejaVu Sans Mono',monospace}
</style></head><body>${body}</body></html>`;
const P = {};

// ===== CheckONOFF · martes 29 · Historias de terror de la quincena: edición prenómina =====
const T = '2026-12-29-carrusel-terror-prenomina', gr = 'linear-gradient(180deg,#1E9A0B 0%,#2BA915 50%,#8EDB6E 100%)';
const terror = (q, s, obj) => doc(gr, `<div class="a t" style="left:72px;right:72px;top:84px;color:#fff;font-size:104px">${q}</div>${obj}
<div class="a" style="left:72px;bottom:60px;background:${NV};color:#fff;font-weight:700;font-size:30px;padding:16px 28px;border-radius:14px">Historias de terror de la quincena</div>
<div class="a" style="right:72px;bottom:74px;font-weight:800;font-size:32px;color:${NV}">${s}/5</div>`);
const arch = (n, f, sel) => `<div class="fx" style="padding:23px 34px;font-size:35px;font-weight:600;border-top:2px solid #E7EAF0;${sel ? 'background:#DDF3D8' : ''}"><div style="display:flex;gap:22px;align-items:center"><div style="width:42px;height:50px;border-radius:6px;background:#1D6F42;color:#fff;font-size:28px;font-weight:800;display:grid;place-items:center">X</div>${n}</div><span style="font-size:27px;color:#556;font-weight:500">${f}</span></div>`;
P[T + '/01'] = () => terror('“La prenómina buena es la que dice FINAL.”', 1, `<div class="a som" style="left:80px;width:920px;top:570px;background:#fff;border-radius:26px;overflow:hidden;transform:rotate(-2.5deg)">
<div style="background:#E9ECF2;padding:22px 34px;font-size:31px;font-weight:700">Nómina › Diciembre › Segunda quincena</div>
${arch('prenomina_FINAL.xlsx', '10:14')}${arch('prenomina_FINAL_2.xlsx', '12:40')}${arch('prenomina_FINAL_buena.xlsx', '13:05')}${arch('prenomina_FINAL_ahora_si.xlsx', '17:52', 1)}${arch('Copia de FINAL_ahora_si.xlsx', '18:03')}</div>`);
const cel = (x, st = '') => `<div style="border-right:2px solid #D5DAE3;border-bottom:2px solid #D5DAE3;padding:20px 20px;font-size:33px;white-space:nowrap;${st}">${x}</div>`;
P[T + '/02'] = () => terror('“Esa fórmula la hizo Toño. Toño renunció en marzo.”', 2, `<div class="a som" style="left:-30px;width:1000px;top:640px;background:#fff;border-radius:0 26px 26px 0;overflow:hidden;transform:rotate(2deg)">
<div class="mono" style="background:#E9ECF2;padding:20px 60px;font-size:28px">fx =SI(H7&gt;9,(H7-9)*TOÑO!$B$4,#¡REF!)</div>
<div style="display:grid;grid-template-columns:1.2fr .8fr 1fr;padding-left:30px">
${['Nombre', 'Extra', 'A pagar'].map(x => cel(x, 'font-weight:800;background:#F4F6FA')).join('')}
${[['Ana L.', '4 h', '#¡REF!'], ['Pedro R.', '7 h', '#¡REF!'], ['Luis M.', '2 h', '#¡REF!'], ['Karla P.', '5 h', '#¡REF!']].map(r => cel(r[0]) + cel(r[1]) + cel(r[2], `color:${ROJO};font-weight:800;background:#FDECEC`)).join('')}</div></div>`);
P[T + '/03'] = () => terror('“Se fue la luz y el checador volvió en ceros.”', 3, `<div class="a som" style="left:200px;width:680px;top:560px;height:600px;border-radius:54px;background:#262C3A;transform:rotate(-3deg)">
<div class="a" style="left:46px;right:46px;top:46px;height:260px;border-radius:24px;background:#0B1510;text-align:center;color:#7CF25C">
<div class="mono" style="font-size:150px;font-weight:700;line-height:1.35">00:00</div><div class="mono" style="font-size:33px">01/01/2000</div></div>
<div class="a" style="left:46px;top:346px;width:250px;display:grid;grid-template-columns:repeat(3,1fr);gap:14px">${Array.from({ length: 9 }, () => '<div style="height:58px;border-radius:12px;background:#4A5266"></div>').join('')}</div>
<div class="a" style="right:80px;top:352px;width:190px;height:200px;border-radius:40px;background:#11161F;border:6px solid #4A5266"><svg viewBox="0 0 100 100" style="width:100%;height:100%"><g fill="none" stroke="#7CF25C" stroke-width="4" stroke-linecap="round"><path d="M50 30a22 22 0 0 1 22 22v10"/><path d="M28 62V52a22 22 0 0 1 10-18"/><path d="M50 42a10 10 0 0 1 10 10v18"/><path d="M40 70V52a10 10 0 0 1 3-7"/><path d="M50 53v22"/></g></svg></div></div>`);
P[T + '/04'] = () => terror('“Los retardos los paso a mano. Son poquitos.”', 4, `<div class="a som" style="left:150px;width:780px;top:530px;height:900px;background:#FFFDF6;transform:rotate(3deg);padding:52px 60px;background-image:repeating-linear-gradient(0deg,transparent 0 76px,#C9D6EA 76px 79px)">
<div style="font-family:Mano;font-size:50px;line-height:79px;color:#1B2A55;margin-top:-26px">Retardos, hojas 1 a <s>4</s> 11<br>Ana 8:17, 8:09, 8:22<br>Pedro ¿8:11 u 8:17?<br>Luis <s>8:05</s> preguntar<br>Karla (ver hoja 6)<br>Jorge: se borró</div></div>`);
P[T + '/05'] = () => doc('#F3F7F1', `<div class="a t" style="left:72px;right:72px;top:84px;font-size:98px">Una sola prenómina. Y sale de las checadas.</div>
<div class="a" style="left:72px;right:72px;top:420px;background:#fff;border-radius:28px;box-shadow:0 30px 70px rgba(17,28,59,.16);overflow:hidden">
<div class="fx" style="background:${VO};color:#fff;padding:28px 38px;font-weight:800;font-size:38px"><span>Prenómina</span><span style="font-weight:600;font-size:30px">16 al 31 de diciembre</span></div>
<div style="display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;font-size:34px">
${['Nombre', 'Días', 'Retardos', 'Extra'].map((x, i) => `<div style="padding:22px ${i ? 10 : 38}px;font-weight:700;color:#4B5563;font-size:29px;${i ? 'text-align:center' : ''}">${x}</div>`).join('')}
${[['Ana L.', '13', '3', '4 h'], ['Pedro R.', '13', '1', '7 h'], ['Luis M.', '12', '0', '2 h'], ['Karla P.', '13', '0', '5 h']].map(r => r.map((x, i) => `<div style="border-top:2px solid #E7EAF0;padding:22px ${i ? 10 : 38}px;font-weight:${i ? 600 : 800};${i ? 'text-align:center' : ''}">${x}</div>`).join('')).join('')}</div></div>
<div class="a" style="left:72px;top:990px;font-size:38px;line-height:1.35;font-weight:500">Escríbenos <b>GUÍA</b> al WhatsApp</div>
<div class="a t" style="left:72px;top:1040px;font-size:80px;color:${VO}">+52 440 180 2213</div>
<img class="a" src="${U('plantillas/logo_full.png')}" style="left:72px;bottom:56px;height:150px">`);

// ===== CheckONOFF · jueves 31 · El primer día de alguien nuevo, en 4 pasos =====
const N = '2026-12-31-carrusel-primer-dia';
const tel = (tit, body) => `<div class="a" style="left:190px;width:700px;top:345px;height:1200px;background:#0E1320;border-radius:84px;padding:22px;box-shadow:0 40px 90px rgba(17,28,59,.3)"><div style="height:100%;background:#fff;border-radius:64px;overflow:hidden"><div style="background:${VO};color:#fff;font-weight:800;font-size:38px;padding:52px 44px 30px">${tit}</div><div style="padding:34px 44px">${body}</div></div></div>`;
const paso = (n, t, tl, bg = '#E4F3DF') => doc(bg, `<div class="a t" style="left:72px;top:76px;width:190px;font-size:270px;line-height:.8;color:${V}">${n}</div><div class="a t" style="left:270px;right:60px;top:78px;font-size:82px">${t}</div>${tl}`);
const campo = (a, b) => `<div style="padding:22px 0;border-bottom:2px solid #E7EAF0"><div style="font-size:27px;color:#556;font-weight:500">${a}</div><div style="font-size:40px;font-weight:700;margin-top:4px">${b}</div></div>`;
const boton = t => `<div style="margin-top:34px;background:${VO};color:#fff;text-align:center;font-weight:800;font-size:38px;padding:28px;border-radius:22px">${t}</div>`;
const chk = t => `<div style="display:flex;gap:24px;align-items:center;padding:28px 0;border-bottom:2px solid #E7EAF0;font-size:37px;font-weight:700;line-height:1.2"><svg width="56" height="56" viewBox="0 0 56 56" style="flex:none"><rect width="56" height="56" rx="14" fill="${V}"/><path d="M15 29l9 9 18-20" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>${t}</div>`;
P[N + '/01'] = () => doc(NV, `<div class="a t" style="left:72px;right:60px;top:90px;font-size:128px;color:#fff">En enero entra gente nueva. ¿Quién anota su primer día?</div>
<div class="a" style="left:150px;width:780px;top:860px;background:#fff;border-radius:34px;padding:44px;transform:rotate(-3deg);box-shadow:0 40px 90px rgba(0,0,0,.45)"><div style="font-size:32px;color:#556;font-weight:500">Lunes 4 de enero, 8:02</div><div style="font-weight:800;font-size:66px;letter-spacing:-.03em;margin-top:8px">Mariana, primer día</div><div style="margin-top:26px;font-size:36px;font-weight:700;color:${ROJO};background:#FDECEC;border-radius:16px;padding:20px 26px">Sin turno, sin aviso y sin checada</div></div>
<div class="a" style="left:72px;bottom:58px;color:#fff;font-size:36px;font-weight:600">Así se resuelve en 4 pasos</div>`);
P[N + '/02'] = () => paso(1, 'La das de alta con su puesto y su turno.', tel('Nueva colaboradora', campo('Nombre', 'Mariana Torres') + campo('Puesto', 'Auxiliar de almacén') + campo('Sucursal', 'Centro') + campo('Turno', 'Lunes a viernes, 8 h') + boton('Guardar')));
P[N + '/03'] = () => paso(2, 'Lee el aviso y firma su convenio.', tel('Antes de empezar', `<div style="font-size:33px;line-height:1.35;color:#374151">Mariana, lee cada documento y decide si lo aceptas.</div>` + chk('Aviso de privacidad') + chk('Convenio de registro de jornada') + `<div style="font-size:30px;line-height:1.4;color:#4B5563;margin-top:26px">El registro hace prueba plena si se acredita que fue acordado con la persona (art. 132 fr. XXXIV LFT).</div>` + boton('Firmar')));
P[N + '/04'] = () => paso(3, 'Checa su entrada desde el celular.', tel('Entrada registrada', `<div style="height:330px;border-radius:30px;background:#CFE8F7;position:relative;overflow:hidden"><svg viewBox="0 0 600 330" style="width:100%;height:100%"><rect width="600" height="330" fill="#DCE6EE"/><rect x="40" y="40" width="130" height="290" fill="#B9C7D3"/><rect x="440" y="80" width="130" height="250" fill="#B9C7D3"/><path d="M180 330c0-80 50-112 120-112s120 32 120 112z" fill="${V}"/><rect x="272" y="180" width="56" height="60" rx="24" fill="#B97A56"/><path d="M222 140c0-64 34-98 78-98s78 34 78 98v66c0 20-16 26-24 10V130H246v86c-8 16-24 10-24-10z" fill="#2B1A14"/><ellipse cx="300" cy="138" rx="56" ry="66" fill="#C98B66"/><path d="M244 122c20-6 60-14 70-46 8 28 26 42 42 46-2-44-22-66-56-66s-56 22-56 66z" fill="#2B1A14"/><circle cx="280" cy="140" r="5.500" fill="#2B1A14"/><circle cx="322" cy="140" r="5.500" fill="#2B1A14"/><path d="M280 166q20 18 42 0" stroke="#7A2E22" stroke-width="6" fill="none" stroke-linecap="round"/></svg></div><div class="t" style="font-size:118px;margin-top:26px">08:02</div>` + campo('Foto y ubicación', 'Sucursal Centro') + campo('Turno', 'A tiempo')));
P[N + '/05'] = () => paso(4, 'Sus horas llegan solas a la prenómina.', tel('Primera semana', ['Lunes 4', 'Martes 5', 'Miércoles 6', 'Jueves 7', 'Viernes 8'].map((d, i) => `<div class="fx" style="padding:23px 0;border-bottom:2px solid #E7EAF0;font-size:38px;font-weight:600"><span>${d}</span><span style="font-weight:800${i == 3 ? `;color:#B45309` : ''}">${i == 3 ? '8 h + 1 h extra' : '8 h'}</span></div>`).join('') + `<div class="fx" style="padding:30px 0;font-size:44px;font-weight:800"><span>Total</span><span style="color:${VO}">41 h</span></div>` + boton('Pasar a prenómina')));
P[N + '/06'] = () => doc(VO, `<div class="a t" style="left:72px;right:60px;top:110px;color:#fff;font-size:120px">¿Cuántas personas nuevas entran en enero?</div>
<div class="a" style="left:72px;right:120px;top:640px;color:#fff;font-size:44px;line-height:1.3;font-weight:500">Te enseñamos cómo se vería su primer día en tu empresa.</div>
<div class="a" style="left:72px;top:830px;color:#fff;font-size:42px;font-weight:500">Escríbenos <b>GUÍA</b> al WhatsApp</div><div class="a t" style="left:72px;top:890px;color:#fff;font-size:100px">+52 440 180 2213</div>
<div class="a" style="left:72px;bottom:60px;background:#fff;border-radius:26px;padding:16px 24px"><img src="${U('plantillas/logo_full.png')}" style="height:150px;display:block"></div>`);

// ===== LinkedIn personal (la firma sí va aquí) =====
const D = '#0F1E36', TE = '#2EC4B6', OR = '#F5B841';
const firma = c => `<div class="a" style="left:60px;bottom:46px;display:flex;align-items:center;gap:20px;font-size:26px;color:${c ? '#3F4B63' : '#C5D0E0'}"><img src="${U('marca_personal/avatar.png')}" style="width:76px;height:76px;border-radius:50%"><div><b style="display:block;font-size:30px;color:${c ? D : '#fff'}">Dr. Garibaldi Corona</b>Médico laboral, fundador de CheckONOFF y Dieloxia</div></div>`;
const mk = (t, c = '#FFE36E') => `<span style="background:linear-gradient(100deg,transparent 1%,${c} 3%,${c} 96%,transparent 99%);border-radius:10px 4px 12px 6px;padding:0 14px">${t}</span>`;
P['2026-12-28-li-cartel-comida/01'] = () => doc('#FBF7EE', `<div class="a nu" style="left:50px;right:50px;top:120px;text-align:center;color:#111">
<div style="font-size:94px">Comer junto a la máquina</div><div style="font-size:112px;margin-top:22px">${mk('no es descanso.')}</div>
<div style="font-size:94px;margin-top:70px">Es</div><div style="font-size:150px;margin-top:6px">${mk('jornada.', '#F7A1AC')}</div>
<div style="font-family:IT;font-weight:500;font-size:44px;letter-spacing:-.01em;line-height:1.35;margin-top:80px;color:#222">Si la persona no puede salir a comer o a reposar, ese tiempo cuenta como trabajo efectivo<br>(art. 64 LFT).</div></div>${firma(1)}`);
P['2026-12-29-li-dato-59/01'] = () => doc(D, `<div class="a t" style="left:60px;right:60px;top:84px;color:#fff;font-size:98px">Jornada diurna, con todo y horas extra: ¿cuál es el máximo a la semana en 2027?</div>
<div class="a" style="left:60px;right:60px;top:670px;display:flex;flex-direction:column;gap:24px">${[['A', '52 horas'], ['B', '59 horas'], ['C', '61 horas']].map(([l, v]) => `<div style="display:flex;align-items:center;background:#fff;border-radius:26px;height:138px;overflow:hidden"><div class="nu" style="width:150px;height:100%;background:${OR};color:${D};display:grid;place-items:center;font-size:80px">${l}</div><div class="t" style="font-size:76px;color:${D};padding-left:44px">${v}</div></div>`).join('')}</div>${firma()}`);
const bar = (d, o, x, c) => `<div class="fx" style="height:74px;gap:16px"><div style="width:62px;font-size:32px;font-weight:700">${d}</div><div style="flex:1;display:flex;height:52px"><div style="width:${o * 9}%;background:${c};border-radius:8px"></div>${x ? `<div style="width:${x * 9}%;background:#D8432F;margin-left:4px;border-radius:8px"></div>` : ''}</div><div style="width:92px;font-size:32px;font-weight:800;text-align:right">${x ? o + '+' + x : o}</div></div>`;
P['2026-12-30-li-comparativa-46/01'] = () => doc('#EEF3F8', `<div class="a t" style="left:60px;right:60px;top:70px;font-size:104px;color:${D}">Las dos semanas suman 46 horas. Solo una paga extra.</div>
${[[60, '#137A70', 'Semana A', [8, 8, 8, 8, 8, 6].map(o => [o, 0]), 'Cero horas extra', '46 ordinarias'], [555, '#137A70', 'Semana B', [[8, 2], [8, 2], [8, 2], [8, 2], [6, 0], [0, 0]], '8 horas extra', '$1,000 por persona']].map(([x, c, t, ds, r, r2], k) => `<div class="a" style="left:${x}px;width:465px;top:430px;height:720px;background:#fff;border-radius:28px;padding:32px 30px;color:${D}"><div class="t" style="font-size:52px;margin-bottom:18px">${t}</div>${ds.map(([o, e], i) => bar(['L', 'M', 'Mi', 'J', 'V', 'S'][i], o, e, c)).join('')}<div class="t" style="font-size:46px;margin-top:28px;color:${k ? '#B5321F' : '#137A70'}">${r}</div><div style="font-size:33px;font-weight:600;margin-top:8px">${r2}</div></div>`).join('')}
<div class="a" style="right:60px;bottom:52px;width:330px;font-size:22px;line-height:1.35;text-align:right;color:#3F4B63">Jornada diurna, salario de $500 diarios. Arts. 59, 61 y 66 LFT.</div>${firma(1).replace('Médico laboral, fundador de CheckONOFF y Dieloxia', 'Médico laboral')}`);
P['2026-12-31-li-humor-proposito/01'] = () => doc('#fff', `<div class="a" style="left:60px;right:50px;top:56px;font-size:47px;font-weight:600;line-height:1.4;color:${D}">— Gerente: Mi propósito es cero horas extra.<br>— RRHH: ¿Y quién cubre el sábado?<br>— Gerente: Pepe.<br>— RRHH: Pepe ya lleva 46.</div>
<div class="a" style="left:60px;right:60px;top:370px;height:810px;border-radius:30px;overflow:hidden;background:${OR}"><svg viewBox="0 0 960 810" style="width:100%;height:100%">
<path d="M150 810c0-150 130-210 330-210s330 60 330 210z" fill="#27406E"/><path d="M400 590l80 110 80-110z" fill="#fff"/><path d="M462 640h36l22 170h-80z" fill="#C62828"/>
<rect x="410" y="490" width="140" height="140" rx="60" fill="#B9795A"/><ellipse cx="292" cy="345" rx="38" ry="54" fill="#B9795A"/><ellipse cx="668" cy="345" rx="38" ry="54" fill="#B9795A"/>
<path d="M300 300c0-150 70-210 180-210s180 60 180 210v70c0 130-80 210-180 210s-180-80-180-210z" fill="#CB8D6B"/>
<path d="M290 300c-20-170 70-250 200-246 130-6 200 90 180 246-20-60-40-90-60-110-80 30-190 20-250-10-30 20-55 60-70 120z" fill="#1E1512"/>
<path d="M352 256q50-44 104-16" stroke="#1E1512" stroke-width="17" fill="none" stroke-linecap="round"/><path d="M508 222q56-36 106 14" stroke="#1E1512" stroke-width="17" fill="none" stroke-linecap="round"/>
<ellipse cx="406" cy="328" rx="50" ry="54" fill="#fff"/><ellipse cx="558" cy="328" rx="50" ry="54" fill="#fff"/><circle cx="428" cy="332" r="17" fill="#1E1512"/><circle cx="580" cy="332" r="17" fill="#1E1512"/>
<path d="M478 350q-22 50 8 56" stroke="#9C5F43" stroke-width="10" fill="none" stroke-linecap="round"/>
<path d="M400 480q22-32 44-8t44-2 44 4 40-10" stroke="#5B1F17" stroke-width="15" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M640 190c26 38 34 52 34 70a34 34 0 0 1-68 0c0-18 10-34 34-70z" fill="#69B7E8"/></svg>
<div class="a t" style="left:40px;right:40px;bottom:34px;font-size:62px;color:#fff;-webkit-text-stroke:12px ${D};paint-order:stroke fill;text-align:center">El propósito, lunes 4 a las 9:05</div></div>${firma(1)}`);
const hl = (t, c = '#FFE36E') => `<span style="background:linear-gradient(transparent 38%,${c} 38%,${c} 88%,transparent 88%);padding:0 6px">${t}</span>`;
P['2027-01-01-li-nota-propositos/01'] = () => doc('#E4DCCB', `<div class="a" style="left:44px;top:56px;width:1010px;height:1250px;background:#FBF8F1;box-shadow:0 20px 60px rgba(60,40,10,.22);transform:rotate(-1.6deg)">
<div style="padding:76px 74px;font-family:Mano;color:#1D2433"><div style="font-size:84px;line-height:1.1">${hl('Tres propósitos')}<br>para quien arma turnos</div>
${[['Un día completo de descanso.', 'Por cada seis de trabajo, con goce de sueldo.'], ['Nadie dobla turno para cubrir.', 'Jornada más extra: máximo 12 horas al día.'], ['Preguntar “¿cómo dormiste?”', 'Y escuchar la respuesta.']].map(([a, b], i) => `<div style="display:flex;gap:30px;margin-top:${i ? 40 : 64}px"><div style="font-size:92px;line-height:1;color:#D9485A">${i + 1}</div><div><div style="font-size:54px;line-height:1.15">${a}</div><div style="font-size:39px;line-height:1.3;color:#3A4152;margin-top:6px">${b}</div></div></div>`).join('')}
<div style="font-size:52px;margin-top:66px">Feliz 2027.</div></div>
<div class="a" style="right:80px;bottom:80px;font-family:Mano;font-size:50px;color:#1d2433;padding:14px 38px;border:4px solid #D9485A;border-radius:50%;transform:rotate(-5deg)">Dr. Garibaldi Corona</div></div>`);

// ===== Innova-Tec (borradores) =====
const IN = '#1D2443', NA = '#EC6544', AZ = '#3981C3';
const itec = osc => `<div class="a" style="left:64px;bottom:54px;display:flex;align-items:center;gap:20px;color:${osc ? '#fff' : IN}"><div style="background:#fff;border-radius:18px;padding:6px"><img src="${U('innovatec/logo.png')}" style="height:96px;display:block"></div><div><div class="nu" style="font-size:44px">Innova-Tec México</div><div style="font-size:30px;font-weight:600;margin-top:4px">WhatsApp +52 33 3021 3199</div></div></div>`;
const wa = (t, h, yo) => `<div style="display:flex;justify-content:flex-${yo ? 'end' : 'start'};margin-top:20px"><div style="max-width:84%;background:${yo ? '#D9FDD3' : '#fff'};border-radius:24px;padding:16px 26px;font-size:32px;line-height:1.28;color:#14213D">${t}<div style="text-align:right;font-size:23px;color:#5B6472;margin-top:4px">${h}</div></div></div>`;
P['2026-12-29-innovatec-dieloxia-1-enero/01'] = () => doc(AZ, `<div class="a" style="inset:0;background:${IN}"></div><div class="a nu" style="left:64px;right:50px;top:70px;font-size:98px;color:#fff">Tu negocio cierra el 1 de enero. <span style="color:#FF8A6B">Tus clientes sí escriben.</span></div>
<div class="a" style="left:190px;width:826px;top:515px;height:620px;background:#EFE7DD;border-radius:36px;overflow:hidden;box-shadow:0 40px 90px rgba(0,0,0,.45)"><div style="background:#0B5E54;color:#fff;font-weight:700;font-size:33px;padding:24px 34px">Ferretería Centro<div style="font-size:25px;font-weight:500;margin-top:2px">1 de enero de 2027</div></div><div style="padding:8px 30px">
${wa('Hola, ¿mañana abren? Necesito 40 tornillos de 3/8', '7:48 p. m.')}${wa('Hola. Mañana sábado abrimos de 9:00 a 14:00. ¿Te los apartamos?', '7:48 p. m.', 1)}${wa('Sí, por favor', '7:49 p. m.')}</div></div>
<div class="a" style="right:64px;bottom:60px;width:350px;text-align:right;color:#fff;font-size:30px;font-weight:600;line-height:1.3">Dieloxia responde el WhatsApp de tu empresa</div>${itec(1)}`);
const ic = { c: '<circle cx="40" cy="40" r="28"/><path d="M40 24v17l12 8"/>', m: '<circle cx="40" cy="40" r="28"/><path d="M40 26v28M26 40h28"/>', i: '<path d="M22 14h26l12 12v40H22z"/><path d="M31 38h20M31 50h14"/>', d: '<path d="M18 30h38v18a16 16 0 0 1-16 16h-6a16 16 0 0 1-16-16z"/><path d="M56 34h6a7 7 0 0 1 0 14h-6M30 12v9M43 12v9"/>' };
P['2026-12-31-innovatec-que-debe-registrar/01'] = () => doc('#F2F3F6', `<div class="a" style="left:0;right:0;top:0;height:540px;background:${IN}"></div><div class="a nu" style="left:64px;right:60px;top:80px;font-size:112px;color:#fff">¿Tu sistema de asistencia guarda <span style="color:#FF8A6B">estos 4 datos?</span></div>
<div class="a" style="left:64px;right:60px;top:450px;color:#fff;font-size:35px;font-weight:500">Los pide la STPS para el registro electrónico de jornada.</div>
<div class="a" style="left:64px;right:64px;top:590px">${[['c', 'Inicio y fin de la jornada', 'Fecha y hora de cada entrada y salida.'], ['m', 'Horas ordinarias y extra', 'Separadas, para pagarlas como corresponde.'], ['i', 'Incidencias', 'Por ejemplo, faltas, vacaciones o incapacidades.'], ['d', 'Periodos de descanso', 'Cuando aplique.']].map(([k, a, b], i) => `<div style="display:flex;gap:38px;align-items:center;padding:30px 0;${i ? 'border-top:3px solid #CDD3DF' : ''}"><svg width="120" height="120" viewBox="0 0 80 80" fill="none" stroke="${NA}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">${ic[k]}</svg><div><div class="nu" style="font-size:60px;color:${IN}">${a}</div><div style="font-size:36px;color:#3A435C;margin-top:8px;font-weight:500">${b}</div></div></div>`).join('')}</div>
<div class="a" style="left:64px;right:64px;top:1400px;background:#fff;border-radius:28px;padding:40px 44px;color:${IN}"><div class="nu" style="font-size:50px">¿Desde cuándo es obligatorio?</div>
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:20px;margin-top:26px">${[['251 o más personas', '1 mayo 2027'], ['51 a 250 personas', '1 enero 2029'], ['11 a 50 personas', '1 enero 2030']].map(([a, b]) => `<div><div style="font-size:31px;font-weight:500">${a}</div><div class="nu" style="font-size:43px;color:#C2452A;margin-top:6px">${b}</div></div>`).join('')}</div></div>
<div class="a" style="right:64px;bottom:64px;width:300px;text-align:right;font-size:25px;line-height:1.35;color:#3A435C">Fuente: STPS, boletín 136/2026 y DOF 16/12/2026</div>${itec(0)}`, 1080, 1920);

(async () => {
  const b = await chromium.launch(); const sel = process.argv.slice(2);
  for (const k of Object.keys(P)) {
    if (sel.length && !sel.some(s => k.includes(s))) continue;
    const cta = k.includes('innovatec') ? 'innovatec' : k.includes('-li-') ? 'garibaldi' : 'checkonoff';
    const h = k.includes('que-debe-registrar') ? 1920 : 1350, out = path.join(R, 'contenido', cta, k + '.jpg'), f = path.join(__dirname, '_tmp.html');
    fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(f, P[k]());
    const pg = await b.newPage({ viewport: { width: 1080, height: h } });
    await pg.goto('file://' + f, { waitUntil: 'load' }); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(200);
    await pg.screenshot({ path: out, type: 'jpeg', quality: 92 }); await pg.close(); fs.unlinkSync(f); console.log('ok', k);
  }
  await b.close();
})();
