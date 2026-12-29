// Chat "Gerentes": todo sale de t. El guion y sus tiempos viven en GUION; el sonido lee window.INFO.
// FOTO REAL: si llega una foto con licencia de una libreta, poner aquí su ruta (cuadrada, con "creo" cerca de CREO) y sustituye al dibujo.
const FOTO_LIBRETA = null, CREO = [556, 610];
const $ = s => document.querySelector(s), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, p) => a + (b - a) * p;
const out = p => 1 - (1 - cl(p)) ** 4, io = p => (p = cl(p), p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2), tr = (t, a, d, e = io) => e((t - a) / d);
const azar = s => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
const T = { toque: 8.35, abre: 8.5, zoom: 9.0, cierra: 10.95, nombre: 30.0, tec: 31.0, fin: 31.35 }, DUR = 34.3;
const GUION = [
  { t: -9, q: 's', h: 'Nómina creó el grupo “Gerentes”' },
  { t: -9, q: 'n', h: '<div class="cta"><div>Centro<b>6</b>horas extra</div><div>Norte<b>0</b>horas extra</div></div>Oigan, Centro trae<br><b>6 horas extra</b> y Norte <b>0</b>' },
  { t: -9, q: 'n', h: 'mismo puesto, mismo horario' },
  { t: 2.0, q: 'n', h: 'quién está mal?', e: [.7, 2.0] },
  { t: 3.25, q: 'c', h: 'yo no' }, { t: 3.5, q: 'yo', h: 'yo tampoco' },
  { t: 5.0, q: 'n', h: 'cómo las cuentan?', e: [4.2, 5.0] },
  { t: 6.3, q: 'c', h: 'las apunto en mi libreta', e: [5.5, 6.3] },
  { t: 7.4, q: 'c', foto: 1 },
  { t: 11.6, q: 'n', h: 'ahí dice “creo”' },
  { t: 13.0, q: 'c', h: 'es que el viernes<br>estuvo pesado', e: [12.2, 13.0] },
  { t: 14.5, q: 'n', h: 'y en Norte?' },
  { t: 16.0, q: 'yo', h: 'en el excel, los viernes' },
  { t: 17.3, q: 'n', h: 'de toda la semana??', e: [16.7, 17.3] },
  { t: 18.8, q: 'yo', h: 'tengo buena memoria' },
  { t: 19.8, q: 'yo', arch: 1 },
  // la pausa: escribe, se detiene, escribe, se detiene, escribe
  { t: 25.2, q: 'n', h: 'o sea que no sé si voy<br>a pagar de más o de menos', e: [20.8, 25.2], on: [[20.8, 22.0], [23.05, 23.75], [24.35, 25.2]] },
  { t: 28.3, q: 'yo', h: 'pues saca el promedio, no?' },
  { t: 29.1, q: 'v', h: 'Visto por Nómina y Centro' },
  { t: 30.0, q: 's', h: 'Nómina cambió el nombre del grupo a<br><b style="font-weight:650;color:#6d1f3d">“Desde el lunes todos checan igual”</b>' },
];
// lo que tú (Norte) tecleas: [inicio, fin, texto]; borra = cuántas letras quita
const TECLEO = [[2.55, 3.4, 'yo tampoco'], [14.8, 15.85, 'en el excel, los viernes'], [17.65, 18.65, 'tengo buena memoria'], [22.2, 22.6, 'jaja'], [23.15, 23.5, '', 4], [27.0, 28.12, 'pues saca el promedio, no?']];
const rnd = azar(53), TEC = [];
for (const [a, b, s, x] of TECLEO) { const n = x || s.length; for (let i = 0; i < n; i++) TEC.push({ t: a + (b - a) * (i + (i ? rnd() * .55 - .27 : 0)) / Math.max(1, n - 1), c: x ? null : s[i] }); }
GUION.filter(m => m.q == 'yo' && m.h).forEach(m => TEC.push({ t: m.t - .02, env: 1 })); TEC.sort((a, b) => a.t - b.t);
const sfx = [{ t: 0.0, k: 'aviso' }, { t: .02, k: 'vibra' }]; TEC.forEach(k => k.env || sfx.push({ t: k.t, k: k.c === null ? 'borra' : k.c == ' ' ? 'espacio' : 'tecla' }));
GUION.forEach(m => m.t > 0 && sfx.push({ t: m.t, k: { yo: 'envio', v: 'nada', s: 'nombre' }[m.q] || (m.q == 'n' ? 'aviso' : 'aviso2') }));
[2.0, 14.5, 25.2, 30.0].forEach(t => sfx.push({ t: t + .02, k: 'vibra' })); sfx.push({ t: T.toque, k: 'toque' }, { t: T.abre, k: 'abre' }, { t: T.cierra, k: 'abre' }, { t: T.tec, k: 'mesa' });
window.INFO = { dur: DUR, sfx, pausa: [19.9, 25.2], final: 30 };
const ICO = { n: ['#c9aede', '#4d2b69', '<rect x="13" y="8" width="26" height="36" rx="5"/><path d="M19 16h14M19 26h2M31 26h2M19 35h2M31 35h2"/>'], c: ['#f0c39c', '#7e3a12', '<path d="M8 21l4-10h28l4 10M11 22v20h30V22M8 21h36M22 42V31h8v11"/>'] };
const NOM = { n: 'Nómina', c: 'Centro', yo: 'Norte (tú)' };
const av = q => `<div class="av" style="background:${ICO[q][0]}"><svg width="52" height="52" fill="none" stroke="${ICO[q][1]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">${ICO[q][2]}</svg></div>`;
function libreta() {
  if (FOTO_LIBRETA) return `<div class="lib"><img src="${FOTO_LIBRETA}" style="width:1000px;height:1000px;object-fit:cover"></div>`;
  let a = ''; for (let i = 0; i < 12; i++) a += `<div class="hoyo" style="top:${50 + i * 92}px"></div><div class="arg" style="top:${50 + i * 92}px"></div>`;
  const l = [['lun', '1 h', 0], ['mar', '1 h', 1], ['jue', '2 h', 2], ['vie', '2 h, creo', 3]], g = azar(9);
  return `<div class="lib"><div class="hoja">${l.map(([d, h, i]) => `<div class="m" style="left:${150 + g() * 14}px;top:${268 + i * 124 + g() * 8}px;transform:rotate(${g() * 3 - 1.5}deg)">${d}</div><div class="m" style="left:${352 + g() * 16}px;top:${266 + i * 124 + g() * 8}px;transform:rotate(${g() * 3 - 2}deg)">${h}</div>`).join('')}
  <div class="m" style="left:150px;top:136px;font-size:84px;color:#7b2c3c">Extras Centro</div><svg style="position:absolute;left:150px;top:252px" width="560" height="24"><path d="M4 12C150 2 330 20 548 8" stroke="#7b2c3c" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/></svg>
  <div class="m" style="left:360px;top:768px;font-size:96px">= 6</div>${a}<div class="cafe" style="top:800px;left:560px"></div></div>
  <svg class="pluma" viewBox="0 0 44 620" style="left:900px;top:-130px"><defs><linearGradient id="pl"><stop offset="0" stop-color="#3b0f22"/><stop offset=".3" stop-color="#b04a6e"/><stop offset=".55" stop-color="#7a2445"/><stop offset="1" stop-color="#2c0a18"/></linearGradient><linearGradient id="mt"><stop offset="0" stop-color="#777"/><stop offset=".35" stop-color="#fff"/><stop offset="1" stop-color="#666"/></linearGradient></defs><rect x="4" y="10" width="36" height="500" rx="16" fill="url(#pl)"/><path d="M6 505h32l-11 85h-10z" fill="url(#mt)"/><path d="M19 588h6l-3 24z" fill="#26365f"/><rect x="4" y="210" width="36" height="12" fill="url(#mt)"/><rect x="31" y="30" width="10" height="170" rx="5" fill="url(#mt)"/></svg>
  <svg class="grano" width="1000" height="1000"><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 .35 0 0 0 0 .25 0 0 0 0 .2 0 0 0 1.4 -.45"/></filter><rect width="1000" height="1000" filter="url(#gr)"/></svg><div class="sol"></div></div>`;
}
const THUMB = { w: 640, h: 400, s: .8, x: -90, y: -300 };
const ARCH = `<div class="arch"><div class="t"><svg width="62" height="74" fill="none" stroke="#7a2445" stroke-width="4" stroke-linejoin="round"><path d="M4 4h36l18 18v48H4zM40 4v18h18" fill="#f3e3ea"/><path d="M14 36h34M14 47h34M14 58h34M26 32v30M37 32v30"/></svg>horas norte.xlsx</div><table><tr><td>lun<td>mar<td>mié<td>jue<td>vie</tr><tr><td>0<td>0<td>0<td>0<td>0</tr></table></div>`;
function montar() {
  const cara = (m, i) => GUION[i - 1].q != m.q, nq = (m, i) => cara(m, i) ? `<span class="q">${NOM[m.q]}</span>` : '', pic = (m, i) => m.q == 'yo' ? '' : cara(m, i) ? av(m.q) : '<div style="width:78px;flex:none"></div>';
  $('#area').innerHTML = GUION.map((m, i) => {
    if (m.q == 's') return `<div class="it" id="m${i}"><div class="sis b0">${m.h}</div></div>`;
    if (m.q == 'v') return `<div class="it" id="m${i}"><div class="vis b0">${m.h}</div></div>`;
    const c = m.foto ? `<div class="foto" id="th"><div style="transform-origin:0 0;transform:translate(${THUMB.x}px,${THUMB.y}px) scale(${THUMB.s})">${libreta()}</div></div>` : m.arch ? ARCH : m.h;
    const e = m.e ? `<div class="it ${m.q}" id="e${i}"><div class="fila">${pic(m, i)}<div class="b">${nq(m, i)}escribiendo<span class="dots"><i></i><i></i><i></i></span></div></div></div>` : '';
    return e + `<div class="it ${m.q}" id="m${i}"><div class="fila">${pic(m, i)}<div class="b" ${m.foto || m.arch ? 'style="padding:12px 18px 18px"' : ''}>${nq(m, i)}${c}</div></div></div>`;
  }).join('');
  $('#marco').innerHTML = `<div id="gl" style="transform-origin:0 0">${libreta()}</div>`;
  $('#tec').innerHTML = ['qwertyuiop', 'asdfghjklñ', 'zxcvbnm'].map((r, i) => `<div class="r">${i == 2 ? '<div class="k" style="width:120px">⇧</div>' : ''}${[...r].map(c => `<div class="k" data-k="${c}">${c}</div>`).join('')}${i == 2 ? '<div class="k" data-k="<" style="width:120px">⌫</div>' : ''}</div>`).join('') + '<div class="r"><div class="k" style="width:150px;font-size:36px">123</div><div class="k" data-k=",">,</div><div class="k" data-k=" " style="width:480px;font-size:34px;color:#8b707d">español</div><div class="k" data-k="?">?</div><div class="k" style="width:150px">↵</div></div>';
  // papel tapiz propio: relojes, libretas y locales a línea
  const g = azar(21), f = ['<circle r="30"/><path d="M0-17V0l12 9"/>', '<rect x="-22" y="-28" width="44" height="56" rx="6"/><path d="M-10-12h20M-10 0h20M-10 12h12"/>', '<path d="M-30-8l6-20h48l6 20M-26-6v34h52V-6M-30-8h60"/>', '<path d="M-22 18L16-20l9 9L-13 27l-13 4z"/>']; let s = '';
  for (let y = 0; y < 13; y++) for (let x = 0; x < 7; x++) s += `<g transform="translate(${90 + x * 172 + (y % 2) * 80 + g() * 30} ${80 + y * 158 + g() * 30}) rotate(${g() * 40 - 20}) scale(${.8 + g() * .4})">${f[(x + y * 3 + (g() * 2 | 0)) % 4]}</g>`;
  $('#dib').innerHTML = `<g fill="none" stroke="#dcc6ba" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">${s}</g>`;
  GUION.forEach((m, i) => { m.el = $('#m' + i); m.al = m.el.offsetHeight; m.b = m.el.querySelector('.b,.b0'); if (m.e) { m.ee = $('#e' + i); m.ea = m.ee.offsetHeight; } });
}
const PISO = 1296;
function render(t) {
  // historia apilada desde abajo
  let y = PISO - 304 * tr(t, T.tec, .5);
  for (let i = GUION.length - 1; i >= 0; i--) {
    const m = GUION[i], p = m.t < 0 ? 1 : tr(t, m.t, .24, out), v = t >= m.t;
    if (m.e) {
      const vis = (m.on || [m.e]).some(([a, b]) => t >= a && t < b), al = t < m.e[0] ? 0 : t < m.t ? tr(t, m.e[0], .22, out) : 1 - p; y -= m.ea * al;
      // al detenerse los puntos se congelan un instante y la burbuja se va; el hueco se queda
      let o = 0, cong = null; for (const [a, b] of (m.on || [m.e])) { if (t >= a) { const fin = b < m.t; o = vis && t < b ? tr(t, a, .15, out) : fin && t >= b ? 1 - tr(t, b + .16, .14, out) : (t < b ? o : 0); if (fin && t >= b) cong = b; else cong = null; } }
      m.ee.style.cssText = `top:${y}px;opacity:${o};visibility:${o > 0 ? 'visible' : 'hidden'}`;
      m.ee.querySelectorAll('i').forEach((d, k) => { const w = Math.max(0, Math.sin(((cong ?? t) - m.e[0]) * 7.5 - k * .85)); d.style.transform = `translateY(${-13 * w}px)`; d.style.opacity = .45 + .55 * w; });
    }
    y -= m.al * p; m.el.style.cssText = `top:${y}px;visibility:${v && y > -900 ? 'visible' : 'hidden'};opacity:${m.t < 0 ? 1 : tr(t, m.t, .1, out)}`;
    const s = m.t < 0 ? 1 : mix(.82, 1, tr(t, m.t, .26, out)); m.b.style.transform = m.q == 'v' ? '' : `scale(${s})`;
  }
  // teclado y caja de texto
  let tx = '', ul = null; for (const k of TEC) { if (k.t > t) break; if (k.env) tx = ''; else if (k.c === null) tx = tx.slice(0, -1); else tx += k.c; ul = k; }
  const act = ul && t - ul.t < .6, vivo = act || (t * 1.9 % 1) < .55;
  $('#caja').innerHTML = (tx ? tx.replace(/ /g, '&nbsp;') : '') + `<span id="cur" style="opacity:${vivo ? 1 : 0}"></span>` + (tx ? '' : '<span style="color:#b39fa7">&nbsp;Mensaje</span>');
  document.querySelectorAll('[data-k]').forEach(e => { const on = ul && !ul.env && t - ul.t < .1 && e.dataset.k == (ul.c === null ? '<' : ul.c); e.style.background = on ? '#c9aede' : ''; e.style.transform = on ? 'translateY(4px)' : ''; e.style.boxShadow = on ? '0 1px 0 #a88e9b' : ''; });
  $('#env').style.background = tx ? '#7a2445' : '#c3a5b1'; $('#env').style.transform = `scale(${ul && ul.env && t - ul.t < .16 ? .88 : 1})`;
  const baja = tr(t, T.tec, .45); $('#ent').style.transform = `translateY(${640 * baja}px)`; $('#fin').style.opacity = tr(t, T.fin, .35, out);
  // cabecera: estado y cambio de nombre
  const quien = GUION.find(m => m.e && (m.on || [m.e]).some(([a, b]) => t >= a && t < b));
  $('#sub').textContent = quien ? NOM[quien.q] + ' escribiendo…' : 'Nómina, Centro y tú';
  const nn = t >= T.nombre, z = tr(t, T.nombre, .4, out); $('#nom').style.visibility = $('#sub').style.visibility = nn ? 'hidden' : ''; $('#nom2').style.cssText = nn ? `transform:translateY(${26 * (1 - z)}px);opacity:${z}` : 'visibility:hidden';
  $('#luz').style.opacity = nn ? .75 * (1 - tr(t, T.nombre, 1.1, out)) : 0;
  // cámara: acercamiento lento en la pausa, regreso seco con el mensaje
  const s = 1 + .055 * tr(t, 20.9, 3.6) * (1 - tr(t, 25.15, .3, out)); $('#cam').style.transform = s == 1 ? '' : `translate(${(1 - s) * 420}px,${(1 - s) * 1200}px) scale(${s})`;
  // foto que se abre, se amplía y se cierra
  const ab = tr(t, T.abre, .36) * (1 - tr(t, T.cierra, .3)), M = $('#marco'), on = ab > .001; M.style.display = $('#vis').style.display = on ? '' : 'none'; $('#vis').style.opacity = ab * .94;
  if (on) {
    const r = $('#th').getBoundingClientRect(), zo = tr(t, T.zoom, .75), S = mix(1.08, 1.5, zo), W = 1080, H = mix(1080, 1190, zo), fy = 330 - 40 * zo;
    // centro de la vista abierta en coordenadas de la libreta
    const cx = mix(500, CREO[0], zo), cy = mix(500, CREO[1], zo), k = mix(THUMB.s, S, ab), w = mix(THUMB.w, W, ab), h = mix(THUMB.h, H, ab);
    M.style.cssText = `left:${mix(r.left, 0, ab)}px;top:${mix(r.top, fy, ab)}px;width:${w}px;height:${h}px;border-radius:${20 * (1 - ab)}px`;
    $('#gl').style.transform = `translate(${mix(THUMB.x, W / 2 - cx * S, ab)}px,${mix(THUMB.y, H / 2 - cy * S, ab)}px) scale(${k})`;
  }
  const d = (e, x, y, o, q = 1) => $(e).style.cssText = `left:${x}px;top:${y}px;opacity:${o};transform:scale(${q});display:${o > 0 ? '' : 'none'}`;
  const tq = cl((t - T.toque + .15) / .12) * (1 - cl((t - T.toque - .06) / .18)), pz = cl((t - T.zoom + .1) / .12) * (1 - cl((t - T.zoom - .72) / .15)), sep = mix(70, 270, tr(t, T.zoom, .75));
  if (t < 8.8) { d('#d1', 500, 1130, tq, 1.25 - .25 * tq); d('#d2', 0, 0, 0); } else { d('#d1', 560 - sep, 880 + sep * .8, pz); d('#d2', 560 + sep, 880 - sep * .8, pz); }
}
document.fonts.load('700 50px Kalam').then(() => document.fonts.ready).then(() => { montar(); render(0); window.LISTO = 1; });
