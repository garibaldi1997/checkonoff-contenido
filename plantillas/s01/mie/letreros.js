// Letreros sobre la mesa. window.T trae los tiempos, window.H cuatro puntos del hule en pixeles por camara.
const F = T.frases, E = T.ev, cl = x => Math.min(1, Math.max(0, x)), eo = x => 1 - (1 - cl(x)) ** 3, io = x => { x = cl(x); return x * x * (3 - 2 * x) }
const w = (k, i) => F[k].w[i].t, D = 160 // pixeles del letrero por unidad de mesa
function resuelve(A, b) { const n = b.length; for (let i = 0; i < n; i++) { let p = i; for (let r = i; r < n; r++) if (Math.abs(A[r][i]) > Math.abs(A[p][i])) p = r;[A[i], A[p]] = [A[p], A[i]];[b[i], b[p]] = [b[p], b[i]]; for (let r = 0; r < n; r++) if (r != i) { const f = A[r][i] / A[i][i]; for (let c = i; c < n; c++) A[r][c] -= f * A[i][c]; b[r] -= f * b[i] } } return b.map((v, i) => v / A[i][i]) }
const W4 = [[-3, 3], [3, 3], [3, -3], [-3, -3]], HM = {}
for (const k in H) { const A = [], b = []; W4.forEach(([x, y], i) => { const [u, v] = H[k][i]; A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u); A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v) }); HM[k] = resuelve(A, b) }
// centro (x,y) en la mesa, giro en grados, escala
function mat(cam, x, y, wd, hg, g, s) { const h = HM[cam], a = g * Math.PI / 180, c = Math.cos(a) * s / D, z = Math.sin(a) * s / D, m = [[c, z, x - c * wd / 2 - z * hg / 2], [z, -c, y - z * wd / 2 + c * hg / 2], [0, 0, 1]], B = [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]], R = B.map(r => [0, 1, 2].map(j => r[0] * m[0][j] + r[1] * m[1][j] + r[2] * m[2][j])); return `matrix3d(${[R[0][0], R[1][0], 0, R[2][0], R[0][1], R[1][1], 0, R[2][1], 0, 0, 1, 0, R[0][2], R[1][2], 0, R[2][2]]})` }
const v = c => `<span class="v ${c}">${c.toUpperCase()}</span>`, a = s => `<div class=a>${s}</div>`, b = s => `<div class=b>${s}</div>`, c = s => `<div class=c>${s}</div>`
const Q = c('¿QUIÉN ABRE') + c('EL SÁBADO?')
const CAR = [[-1, Q, -1.2], [F.ojo.t - .06, a('No le pierda el ojo') + b('A LA LLAVE'), 1], [F.toca.t - .06, a('Le tocaba al') + b(v('rojo')), -.8], [F.cambio.t - .06, a('El rojo lo cambió') + b(`<span style="font:700 71px Rubik;color:#fff">con el</span> ${v('azul')}`), 1.1],
[F.ama.t - .06, a('El azul, con el') + `<div class=b style="font-size:104px">${v('amarillo')}</div>`, -1], [F.grupo.t - .06, a('Y el amarillo preguntó') + b('EN EL GRUPO'), .8], [F.pulgar.t - .06, a('El rojo mandó') + b('UN PULGAR'), -1], [F.es.t - .06, c('¡Y PULGAR') + b('ES PULGAR!'), 1.2],
[F.ahi.t - .06, b('¡AHÍ VA,') + b('AHÍ VA!'), -1.2], [F.vuelta.t - .06, c('¡Y DA LA') + b('VUELTA!'), 1], [F.q2.t - .06, Q, -.9], [E.arena[0] + .16, '<div class=g>¿QUIÉN?</div>', .7],
[F.rojo.t - .08, `<div class=g style="font-size:150px"><span style="color:#fff">¡EL</span> ${v('rojo')}!</div>`, -1.1], [F.sabe.t - .06, a('Nomás que el rojo') + b('NO SABE'), 1], [F.carne.t - .06, a('Su pulgar era para') + `<div class=b style="font-size:100px">LA CARNE ASADA</div>`, -.9], [E.cierre, a('Un pulgar no es') + `<div class=b style="font-size:75px">UN CAMBIO DE TURNO</div>`, 0]]
// mano con pulgar arriba, dibujo propio
const PUL = `<svg width=230 height=230 viewBox="0 0 230 230"><circle cx=115 cy=115 r=108 fill="#D8121C" stroke="#17233F" stroke-width=7 /><circle cx=115 cy=115 r=90 fill="#fffdf6"/><g stroke="#17233F" stroke-width=7 stroke-linejoin=round stroke-linecap=round><path fill="#1450C8" d="M46 112h27v62H46q-6 0-6-6v-50q0-6 6-6z"/><path fill="#FFC400" d="M74 112c16-8 27-26 30-48 2-14 9-21 19-19 13 3 17 18 14 33-2 9-4 16-7 22h34c22 0 24 25 9 27 12 4 10 23-4 24 8 5 5 20-8 21 4 8-2 15-13 15h-37c-14 0-25-6-37-11z"/><path fill=none d="M172 127h-28M168 151h-24M160 172h-18"/></g></svg>`
const capa = document.getElementById('capa'), mk = (h, cs) => { const d = document.createElement('div'); d.className = 'p ' + cs; d.innerHTML = h; capa.append(d); return d }
const car = mk('', 'car'), az = mk('<i class=azul></i>¿Carne asada el sábado?', 'bur largo'), am = mk('<i class=amarillo></i>¿Quién me cubre?', 'bur'), es = mk('<i class=amarillo></i><b></b><b></b><b></b>', 'bur esc'), pu = mk(PUL, ''), ma = mk('<img src=tex/logo.png><div>turnos y<br>coberturas</div>', 'marca')
const som = (el, al) => el.style.filter = `drop-shadow(${3 + 30 * al}px ${5 + 34 * al}px ${3 + 20 * al}px rgba(28,46,6,${.5 - .25 * al}))`
function pon(el, cam, x, y, g, t, t0, t1 = 1e9, s = 1) { const u = eo((t - t0) / .2), q = io((t - t1) / .3); if (t < t0 || q >= 1) { el.style.display = 'none'; return } el.style.display = ''; som(el, 1 - u); el.style.opacity = cl((t - t0) / .06 + .25); el.style.transform = mat(cam, x + q * .6, y - q * 4, el.offsetWidth, el.offsetHeight, g + (1 - u) * -5 + q * 14, s * (1 + .42 * (1 - u))) }
let ult = -1
window.render = async (t, src) => {
  const im = document.getElementById('foto'); if (im.getAttribute('src') != src) { im.src = src; await im.decode() }
  const cam = t >= E.cierre ? 'cerca' : 'mesa'; let k = 0; CAR.forEach((q, i) => { if (t >= q[0]) k = i }); if (k != ult) { car.innerHTML = '<div class=m></div>' + CAR[k][1]; car.style.height = ''; ult = k }
  const t0 = CAR[k][0]; if (cam == 'mesa') { pon(car, cam, -.21, 5.12, CAR[k][2] + (k ? 0 : 1.2 * Math.sin(t * 7) * Math.exp(-t * 2)), t, t0); if (!k) som(car, 0) } else { som(car, 0); car.style.opacity = 1; car.style.transform = mat(cam, -.02, .875, car.offsetWidth, car.offsetHeight, -1, .222) }
  const [CA, PU] = E.cae
  pon(es, cam, 1.55, -2.47, 1, t, E.escribe, CA - .02, .85); if (t >= CA) es.style.display = 'none'; [...es.querySelectorAll('b')].forEach((d, i) => d.style.transform = `translateY(${-13 * Math.max(0, Math.sin((t - E.escribe) * 9 - i * .9))}px)`)
  if (t < E.reve) { pon(am, cam, .42, -2.47, -1, t, CA, E.vuela[0], .85); pon(pu, cam, -2.33, -2.5, -9, t, PU, E.vuela[0] + .06, .85); az.style.display = 'none' }
  else if (cam == 'mesa') {
    const m = E.vuela[1], q = io((t - m) / .42); pon(az, cam, -.33, -1.6, .5, t, E.chat, 1e9, .7); pon(am, cam, -.95, -2.44, -.5, t, E.chat + .22, 1e9, .74)
    pon(pu, cam, 1.45 + q * .63, -2.44 + q * .84, -9 + q * 14 + (t > m + .42 ? 9 * Math.sin((t - m - .42) * 7.5) * Math.exp(-(t - m - .42) * .9) : 0), t, E.chat + .44, 1e9, .68 * (1 + .55 * Math.sin(Math.PI * q) + .16 * Math.exp(-Math.max(0, t - m - .42) * 7) * (t > m + .42))); som(pu, Math.sin(Math.PI * q) * .8 + Math.max(0, 1 - eo((t - E.chat - .44) / .2)))
    const on = t > m + .42; az.style.background = on ? '#FFF27A' : ''; am.style.opacity = on ? Math.max(.62, 1 - (t - m - .42) * 2) : am.style.opacity
  } else az.style.display = am.style.display = pu.style.display = 'none'
  // cierre: el cartel se va y en su lugar cae la tarjeta con el logo oficial, de frente y sin deformar
  if (cam == 'cerca' && t > E.marca - .1) { const q = io((t - E.marca + .1) / .26); car.style.transform = `translate(${q * 260}px,${-q * 760}px) rotate(${q * 9}deg) ` + car.style.transform }
  { const u = eo((t - E.marca) / .2); ma.style.display = t < E.marca ? 'none' : ''; som(ma, 1 - u); ma.style.opacity = cl((t - E.marca) / .06 + .25); ma.style.transformOrigin = '50% 50%'; ma.style.transform = `translate(110px,311px) scale(${1 + .3 * (1 - u)}) rotate(${-4 * (1 - u)}deg)` }
  let z = 1, sx = 0; if (t > E.arena[0] && cam == 'mesa') z = 1 + .05 * cl((t - E.arena[0]) / (E.reve - E.arena[0])) * (1 - eo((t - E.reve) / .25)); if (cam == 'cerca') z = 1 + .03 * io((t - E.cierre) / (E.marca - E.cierre))
  const g = [...E.carta].filter(x => t >= x && t < x + .25)[0]; if (g) sx = 5 * Math.sin((t - g) * 60) * (1 - (t - g) / .25)
  document.getElementById('mundo').style.transform = `translateY(${sx}px) scale(${z})`
}
document.fonts.load('10px Bungee').then(() => document.fonts.load('700 10px Rubik')).then(() => document.fonts.load('500 10px Rubik')).then(() => window.LISTO = 1)
