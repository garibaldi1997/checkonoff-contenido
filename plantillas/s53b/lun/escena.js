// Llamada "Si nadie se quedó". render(t) es determinista. Tiempos: window.D (sale de sonido.py); esquinas: window.ESQ (sale de escena.py).
// FOTO REAL: para poner una persona, cambia TOMAS.A.img por la foto (1080x1920) y deja la libreta como recorte aparte; textos y tiempos no cambian.
const $ = i => document.getElementById(i), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mez = (a, b, k) => a + (b - a) * k, paso = (t, a, d) => cl((t - a) / d), sal = k => 1 - (1 - k) ** 3, sua = k => k * k * (3 - 2 * k)
const E = D.ev, FR = Object.fromEntries(D.frases.map(f => [f.id, f]))
const azar = s => { let a = s * 2654435761 >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 } }
const imgs = {}; for (const k of 'APBC') { imgs[k] = new Image; imgs[k].src = `tomas/${k}.${window.EXT||"jpg"}` }
// camara: [zoom inicial, zoom final, centro x, centro y]
const COLG = E.colgar + .46
const TOMAS = [{ k: 'A', a: 0, b: E.corteP, z: [1.0, 1.085], c: [500, 1150] }, { k: 'P', a: E.corteP, b: E.corteB, z: [1.0, 1.07], c: [700, 950] }, { k: 'B', a: E.corteB, b: E.corteA2, z: [1.0, 1.05], c: [560, 1050] }, { k: 'A', a: E.corteA2, b: COLG, z: [1.085, 1.10], c: [500, 1150] }, { k: 'C', a: COLG, b: E.dur + 1, z: [1.10, 1.06], c: [500, 1150] }]
function homo(w, h, q) { // matriz de proyeccion: rectangulo -> 4 esquinas
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3, de = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / de, i = (dx1 * sy - sx * dy1) / de
  return `matrix3d(${(x1 - x0 + g * x1) / w},${(y1 - y0 + g * y1) / w},0,${g / w},${(x3 - x0 + i * x3) / h},${(y3 - y0 + i * y3) / h},0,${i / h},0,0,1,0,${x0},${y0},0,1)` }
// --- lo que se apunta: [texto, x, renglon, tamaño, inicio, duracion, color]
const AZ = '#1b2658', RO = '#9c2415'
const NOTAS = [['60  h extra', 190, 262, 250, -9, 0, AZ], ['30 personas', 190, 484, 225, E.treinta, .62, AZ], ['48', 190, 704, 240, E.c48, .4, AZ], ['46 h', 455, 704, 250, E.c46, .5, RO], ['vie 1 ene', 850, 640, 135, E.c46 + .55, .4, RO], ['sobran 2', 850, 752, 150, E.dos, .5, RO], ['30 × 2 = 60 h', 190, 936, 245, E.cuenta, .8, AZ], ['60 × $125', 190, 1166, 245, E.por, .55, AZ], ['= $7,500', 175, 1396, 240, E.igual, .8, RO], ['/ semana', 850, 1392, 108, E.sem, .55, AZ]]
const T = $('tinta').getContext('2d')
function tinta(t) {
  T.clearRect(0, 0, 1310, 1575); let n = 0
  for (const [s, x0, y, tam, a, d, c] of NOTAS) { n++; const k = d ? paso(t, a, d) : 1; if (!k || !tam) continue
    T.font = `${tam}px Pluma`; T.fillStyle = c; const L = [...s].filter(q => q != ' ').length, r = azar(n * 7 + 1); let x = x0, j = 0
    for (const q of s) { const w = T.measureText(q).width, giro = (r() - .5) * .035, sub = (r() - .5) * 9; if (q != ' ') { const kk = cl(k * L * 1.0 - j++); if (kk > 0) { T.save(); T.globalAlpha = .9; T.translate(x, y + sub); T.rotate(giro - .012); if (kk < 1) { T.beginPath(); T.moveTo(-20, -tam); T.lineTo(-20 + (w + 50) * kk + tam * .12, -tam); T.lineTo(-20 + (w + 50) * kk - tam * .12, tam * .5); T.lineTo(-20, tam * .5); T.clip() } T.fillText(q, 0, 0); T.restore() } } x += w } }
  const raya = (p, a, d, c, g) => { const k = paso(t, a, d); if (!k) return; T.strokeStyle = c; T.lineWidth = g; T.lineCap = T.lineJoin = 'round'; T.globalAlpha = .88; T.beginPath(); const m = Math.max(1, Math.floor(p.length * k)); p.slice(0, m).forEach((q, i) => i ? T.lineTo(...q) : T.moveTo(...q)); T.stroke(); T.globalAlpha = 1 }
  raya(Array.from({ length: 18 }, (_, i) => [170 + i * 14, 668 - i * 3.0 + 5 * Math.sin(i)]), E.tacha, .2, RO, 11)
  raya(Array.from({ length: 60 }, (_, i) => { const a = -2.2 + i / 59 * 6.75; return [276 + (128 + i * .2) * Math.cos(a), 192 + (96 + i * .2) * Math.sin(a)] }), -9, .1, RO, 9)
  raya(Array.from({ length: 30 }, (_, i) => [345 + i * 14, 1452 + 6 * Math.sin(i * .5) - i * .5]), E.igual + .85, .25, RO, 10) }
const L = $('lcd').getContext('2d')
function lcd(t) { L.clearRect(0, 0, 1200, 420); L.fillStyle = '#2a0f02'; L.globalAlpha = .9; const fin = t >= E.colgar, s = Math.floor(Math.min(t, E.colgar)), h = `00:${String(s).padStart(2, '0')}`; L.font = '150px LCD'; L.textAlign = 'left'
  L.fillText(fin ? 'LLAMADA FINALIZADA' : 'EN LLAMADA', 60, 145); L.font = '250px LCD'; L.fillText(h, 60, 355)
  if (!fin) { L.globalAlpha = .8; for (let i = 0; i < 14; i++) { const v = voz('j', t - i * .05); const a = Math.round(8 + v * 110); L.fillRect(680 + i * 32, 330 - a, 20, a) } } }
const voz = (q, t) => { const a = D.voz[q], i = t * 60; return i < 0 ? 0 : a[Math.min(a.length - 1, i | 0)] || 0 }
const K = $('calc').getContext('2d'), SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', ' ': '' }
const tec = E.teclas, MOM = [[-1, '0'], [tec[1], '3'], [tec[1], '30'], [tec[2], '2'], [tec[3], '60'], [tec[4], '1'], [tec[5], '12'], [tec[6], '125'], [E.igual - .28, '7500']]; MOM[1][0] = tec[0]; MOM[2][0] = tec[1]
function calc(t) { K.clearRect(0, 0, 960, 340); K.fillStyle = '#12160f'; let v = '0'; for (const [a, s] of MOM) if (t >= a) v = s; const w = 120, h = 210; let x = 960 - 60 - v.length * 158; K.save(); K.transform(1, 0, -.09, 1, 25, 0)
  for (const q of v) { const g = 24, y = 62; const R = { a: [x + 14, y, w - 28, g], b: [x + w - g, y + 12, g, h / 2 - 18], c: [x + w - g, y + h / 2 + 8, g, h / 2 - 18], d: [x + 14, y + h - g, w - 28, g], e: [x, y + h / 2 + 8, g, h / 2 - 18], f: [x, y + 12, g, h / 2 - 18], g: [x + 14, y + h / 2 - g / 2, w - 28, g] }
    K.globalAlpha = .045; for (const s in R) K.fillRect(...R[s]); K.globalAlpha = .88; for (const s of SEG[q]) K.fillRect(...R[s]); x += 158 } K.restore() }
// --- dialogo: lo mas nuevo entra abajo; lo anterior sube, se encoge y se apaga (se lee en orden aun sin sonido)
const BL = [
  { fin: E.corteP, alto: 345, bajo: 468, L: [{ q: 'j', gancho: 1, s: [['j1a', '¿60 horas extra?|'], ['j1b', 'Si nadie se quedó.']], quien: 'El dueño' }, { q: 'd', s: [['d1', 'Por eso le marqué.']], quien: 'Nómina' }, { q: 'j', s: [['j2a', 'A ver,'], ['j2b', 'explíqueme.']] }, { q: 'd', s: [['d2a', 'Son treinta,'], ['d2b', 'los del turno de día.']] }, { q: 'd', s: [['d2c', 'Ocho horas,|de lunes a sábado.']] },
    { q: 'j', s: [['j3a', 'Cuarenta y ocho,'], ['j3b', 'como siempre.']] }, { q: 'd', s: [['d3b', 'Nomás que el viernes,|'], ['d3c', 'el máximo baja a 46.']] }, { q: 'j', s: [['j4', '¿Y?']] }, { q: 'd', s: [['d4a', 'Pues…'], ['d4b', 'nos sobran dos|por persona.']] }] },
  { fin: E.corteB, alto: 400, bajo: 545, L: [{ q: 'j', tam: 100, s: [['j5', 'Sesenta.']], quien: 'El dueño' }, { q: 'd', tam: 72, s: [['d5', 'Cada semana.']], quien: 'Nómina' }, { q: 'j', tam: 72, s: [['j6', '¿Y eso en dinero?']] }] },
  { fin: E.corteA2, alto: 345, bajo: 460, L: [{ q: 'd', s: [['d6a', 'Si ganan $500 diarios,|'], ['d6b', 'la hora doble sale en $125.']] }, { q: 'd', tam: 70, s: [['d6c', 'Son siete mil quinientos.']] }, { q: 'j', s: [['j7', '¿Al mes?']] }, { q: 'd', s: [['d7', 'A la semana.']] }] },
  { fin: COLG, alto: 345, bajo: 468, L: [{ q: 'j', s: [['j8a', 'No,'], ['j8b', 'pues muévale al horario.']] }, { q: 'd', s: [['d8', '¿Antes del lunes 4?']] }, { q: 'j', tam: 84, s: [['j9', 'Pero ya.']] }] }]
const DIA = []
for (const b of BL) { b.L.forEach((o, m) => { DIA.push(o); o.bl = b; const e = o.e = document.createElement('div'); e.className = 'f ' + o.q; o.tam ??= 62; e.style.cssText = `top:0;font-size:${o.tam}px;transform-origin:${o.q == 'j' ? 'left' : 'right'} top`; if (o.quien) { e.innerHTML = `<span class=q>${o.quien}</span>`; o.lab = e.firstChild }; o.w = []
  for (const [id, s] of o.s) { const f = FR[id], P = s.split('|'), tot = s.replace(/\|/g, ' ').trim().split(/\s+/).length; let n = 0
    P.forEach((p, i) => { const ws = p.trim().split(/\s+/).filter(Boolean); if (ws.length) { const x = document.createElement('span'); x.className = 'w'; x.textContent = ws.join(' '); if (o.gancho) x.style.fontSize = id == 'j1a' ? '108px' : '62px'; if (e.lastChild?.className == 'w') e.append(' '); e.append(x); o.w.push([x, tot == f.w.length ? f.w[n].t : f.t + f.d * n / tot]); n += ws.length } if (i < P.length - 1) e.append(document.createElement('br')) }) }
  o.a = o.gancho ? -9 : o.w[0][1]; $('textos').append(e) }); b.L.forEach((o, m) => { o.n1 = b.L[m + 1]?.a ?? 1e9; o.n2 = Math.min(b.fin, b.L[m + 2]?.a ?? 1e9) }) }
const seg = `00:${String(Math.floor(E.colgar)).padStart(2, '0')}`
$('cierre').innerHTML = `<div id=c1 style="font-size:42px;color:#ffc886;font-weight:500">Llamada finalizada · ${seg}</div><div id=c2 style="font-size:57px;font-weight:600;letter-spacing:-.025em;line-height:1.14;margin-top:18px;white-space:nowrap;text-shadow:0 2px 26px #04070f">¿Cuántos tienes de día con 48 h?</div><div id=c3 style="font-size:57px;font-weight:600;letter-spacing:-.025em;line-height:1.14;margin-top:10px;color:#ffc886;text-shadow:0 2px 26px #04070f">Por 2: esas son tus horas<br>extra a la semana.</div>`
const marca = document.createElement('div'); marca.id = 'marca'; marca.style.cssText += 'right:70px;top:300px'; marca.innerHTML = '<img src=logo.png>CheckONOFF'; document.body.append(marca)
const P = $('polvo').getContext('2d'), G = $('grano').getContext('2d'), MO = (() => { const r = azar(9); return Array.from({ length: 34 }, () => [r() * 760, 620 + r() * 760, r() * 6.28, 1 + r() * 2.4, r()]) })()
const VP = (() => { const r = azar(4); return Array.from({ length: 9 }, () => [r(), r(), r()]) })()
window.render = t => {
  const o = TOMAS.find(q => t >= q.a && t < q.b) || TOMAS.at(-1), k = cl((t - o.a) / (Math.min(o.b, E.dur) - o.a)), z = mez(...o.z, sua(k) * .4 + k * .6)
  const vx = 3.2 * Math.sin(t * .73) + 1.7 * Math.sin(t * 1.61 + 1), vy = 2.6 * Math.sin(t * .59 + 2) + 1.4 * Math.sin(t * 1.37), go = o.k == 'C' ? 7 * Math.exp(-(t - o.a) * 16) * Math.cos((t - o.a) * 70) : 0, zz = z * 1.012
  $('mundo').style.transform = `translate(${cl(vx, -6, 6) + o.c[0] * (1 - zz)}px,${vy + go + o.c[1] * (1 - zz)}px) scale(${zz})`
  if ($('foto').dataset.k != o.k) { $('foto').src = imgs[o.k].src; $('foto').dataset.k = o.k }
  $('mundo').style.filter = `brightness(${1 + .012 * Math.sin(t * 5.1) * Math.sin(t * 1.9)})`
  const q = ESQ[o.k]; tinta(t); lcd(t); calc(t); $('tinta').style.transform = homo(1310, 1575, q.libreta); $('lcd').style.transform = homo(1200, 420, q.tel); $('calc').style.transform = homo(960, 340, q.calc); $('calc').style.display = 'block'
  $('tinta').style.filter = o.k == 'P' ? 'blur(5px)' : 'none'
  $('velo').style.background = o.k == 'B' ? 'linear-gradient(#04070fee 0,#04070fd8 26%,#04070f00 38%)' : `linear-gradient(#04070f80 0,#04070f${o.k == 'P' ? '70' : '66'} 26%,#04070f00 38%)`
  P.clearRect(0, 0, 1080, 1920); if (o.k == 'A' || o.k == 'C') { for (const [x, y, f, r, b] of MO) { const a = .10 + .16 * Math.sin(t * .8 + f) ** 2; P.fillStyle = `rgba(255,205,140,${a * (.4 + b * .6)})`; P.beginPath(); P.arc((x + t * (5 + b * 9) + 14 * Math.sin(t * .5 + f)) % 1000, y - t * 5 * b + 10 * Math.sin(t * .4 + f), r, 0, 7); P.fill() }
    for (let i = 0; i < 9; i++) { const u = (t * .17 + VP[i][0]) % 1, x = 212 + 16 * Math.sin(u * 5 + VP[i][1] * 6 + t * .4) + (VP[i][2] - .5) * 40, y = 690 - u * 190, r = 24 + u * 44, g = P.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(210,215,235,${.075 * Math.sin(u * Math.PI)})`); g.addColorStop(1, 'rgba(210,215,235,0)'); P.fillStyle = g; P.fillRect(x - r, y - r, r * 2, r * 2) } }
  for (const o of DIA) { const v = t >= o.a - .05 && t < o.n2; o.e.style.display = v ? 'block' : 'none'; if (!v) continue
    const u = sal(paso(t, o.n1 - .06, .2)), y0 = o.gancho ? 345 : o.bl.bajo, esc = mez(1, o.gancho ? .56 : 44 / o.tam, u); o.e.style.transform = `translateY(${mez(y0, o.bl.alto, u)}px) scale(${esc})`; o.e.style.opacity = mez(1, .72, u); if (o.lab) o.lab.style.opacity = .8 * (1 - u)
    for (const [x, a] of o.w) { const k = o.gancho ? 1 : sal(paso(t, a - .05, .13)); x.style.opacity = k; x.style.transform = `translateX(${(1 - k) * (o.q == 'j' ? -16 : 16)}px)` } }
  const c = t - COLG; for (const [i, a] of [['c1', .1], ['c2', .3], ['c3', .7]]) { $(i).style.opacity = c > 0 ? sal(paso(c, a, .22)) : 0 } marca.style.opacity = sal(paso(c, 1.1, .3))
  const r = azar(1 + Math.round(t * 30) * 13), im = G.createImageData(540, 960), d = new Uint32Array(im.data.buffer); let s = r() * 4294967296 >>> 0; for (let i = 0; i < d.length; i++) { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; const v = 128 + ((s & 127) - 64); d[i] = 0xff000000 | v << 16 | v << 8 | v } G.putImageData(im, 0, 0) }
Promise.all([document.fonts.load('80px Pluma'), document.fonts.load('80px LCD'), document.fonts.load('500 60px Inter'), document.fonts.load('600 60px Inter'), document.fonts.load('400 60px Inter'), ...Object.values(imgs).map(i => i.decode())]).then(() => { window.LISTO = 1 })
