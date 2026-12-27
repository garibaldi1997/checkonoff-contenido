// 31/12: la jornada baja un escalón cada enero; 10 personas dejan 80 horas sin cubrir en 2030.
import { THREE, mundo, titulo, subtitulos, at, son, sfx, az, C, palabras } from '../mundo.js';
import { iris, tarjeta, cierre, viste, lienzo, contador } from '../cierre.js';
import { RoundedBoxGeometry } from '../lib/RoundedBoxGeometry.js';
export default async function () {
  const M = await mundo({ fov: 30 }), { ojo, mira, amb } = M, tl = gsap.timeline({ paused: true });
  const T = { man: at('Mañana'), y30: at('Y', 1) , te: at('Te'), turnos: at('turnos'), es: at('Es', 1), diurna: at('diurna'), enero: at('enero'), baja: at('baja'), menos2: at('dos', 1), h44: at('cuarenta', 3), h42: at('cuarenta', 4), h40: at('cuarenta', 5),
    parece: at('Parece'), haz: at('Haz'), diez: at('diez'), hoy: at('Hoy', 1), c480: at('cuatrocientas'), en: at('En', 1), c400: at('cuatrocientas', 1), faltan: at('Faltan'), ochenta: at('ochenta', 1), quien: at('Quién'), son: at('Son'), mas: at('más'), o: at('O'), rol: at('rol'), on: at('CheckONOFF'), cuantas: at('cuántas'), lleva: at('lleva'), cta: at('Escríbenos'), guia: at('GUÍA') };
  T.y30 = at('en') - .1; T.es = at('jornada') - .4;
  const dur = palabras.at(-1).t + palabras.at(-1).d + 1.5, fondo = (hex, t, d = .45) => tl.to(amb, { ...M.color(hex), duration: d, ease: 'power2.inOut' }, t);
  Object.assign(amb, M.color(C.navy)); const K = '#6BE3A2', clave = (d, c) => d.style.setProperty('--k', c);
  const salto = (p, t, h = .5, d = .34) => tl.to(p.G.position, { y: `+=${h}`, duration: d / 2, ease: 'power2.out' }, t).to(p.G.position, { y: `-=${h}`, duration: d / 2, ease: 'power2.in' }, t + d / 2).to(p.cuerpo.scale, { y: .86, x: 1.09, z: 1.09, duration: .06 }, t + d).to(p.cuerpo.scale, { y: 1, x: 1, z: 1, duration: .24, ease: 'back.out(2.5)' }, t + d + .06);
  const hombros = (p, t, t2, z = 1.5) => p.br.forEach((b, k) => tl.to(b.rotation, { z: (k ? 1 : -1) * z, duration: .2, ease: 'back.out(2)' }, t).to(b.rotation, { z: (k ? 1 : -1) * .22, duration: .22 }, t2));

  // ---------- 1. la escalera ----------
  const HH = [48, 46, 44, 42, 40], ALT = [4.3, 3.62, 2.94, 2.26, 1.58], ex = k => (k - 2) * 1.62, E = HH.map((h, k) => {
    const g = new THREE.Group(), c = ['#5B7BD8', C.verde, '#58D596', '#8FE3B2', '#FFFFFF'][k]; const b = new THREE.Mesh(new RoundedBoxGeometry(1.54, ALT[k], 2, 4, .13), M.mat(c)); b.position.y = ALT[k] / 2; b.castShadow = b.receiveShadow = true; g.add(b);
    const n = M.texto3d(String(h), .62, .12, k ? C.tinta : '#fff'); n.position.set(0, ALT[k] - .86, 1.03); g.add(n);
    const a = M.texto3d(String(2026 + k), .25, .05, k ? C.tinta : '#fff'); a.position.set(0, ALT[k] - 1.3, 1.02); g.add(a); g.position.x = ex(k); M.s.add(g); return g; });
  const P = M.persona(2); viste(P, '#FFFFFF'); P.G.position.set(ex(0), ALT[0], .1); P.G.rotation.y = .35;
  Object.assign(ojo, { x: 1.6, y: 5.6, z: 30 }); Object.assign(mira, { x: 0, y: 2.55, z: 0 }); tl.to(ojo, { x: -1.6, z: 28.6, duration: T.te, ease: 'sine.inOut' }, 0);
  const baja = (k, t, d = .4) => { tl.to(P.G.position, { x: ex(k), duration: d, ease: 'power1.inOut' }, t).to(P.G.position, { y: ALT[k - 1] + .75, duration: d * .4, ease: 'power2.out' }, t).to(P.G.position, { y: ALT[k], duration: d * .6, ease: 'power2.in' }, t + d * .4)
    .to(E[k].position, { y: -.22, duration: .07 }, t + d).to(E[k].position, { y: 0, duration: .35, ease: 'back.out(3)' }, t + d + .07).to(P.G.position, { y: ALT[k] - .22, duration: .07 }, t + d).to(P.G.position, { y: ALT[k], duration: .35, ease: 'back.out(3)' }, t + d + .07); son(t + d, 'bloque', 1); };
  salto(P, .12, .4, .3); son(.42, 'pop', .8); const v48 = at('cuarenta', 0); salto(P, v48 - .3, .7, .4); son(v48 + .1, 'bloque', 1); tl.to(E[0].scale, { x: 1.08, z: 1.08, duration: .1 }, v48 + .1).to(E[0].scale, { x: 1, z: 1, duration: .3, ease: 'back.out(3)' }, v48 + .2);
  baja(1, T.man + .25, .45); baja(2, T.y30 + .05, .27); baja(3, T.y30 + .42, .27); baja(4, at('cuarenta', 2) - .32, .32);
  clave(titulo(tl, 0, T.man - .03, 'Hoy: *48 h*', { y: 300, size: 138, color: '#fff' }), '#9DB6FF'); clave(titulo(tl, T.man, T.y30 - .03, 'Mañana: *46 h*', { y: 300, size: 128, color: '#fff' }), K); clave(titulo(tl, T.y30, T.te - .03, '2030: *40 h*', { y: 300, size: 138, color: '#fff' }), K);
  clave(titulo(tl, T.te, T.es - .05, '¿Te alcanzan|los *turnos*?', { y: 300, size: 118, color: '#fff' }), K);
  hombros(P, T.te, T.es - .1); tl.to(P.cabeza.rotation, { y: -.8, duration: .25 }, T.te + .1).to(P.cabeza.rotation, { y: .4, duration: .3 }, T.te + .6).to(P.cabeza.rotation, { y: 0, duration: .2 }, T.es);
  tl.to(ojo, { x: 2.2, y: 4.2, z: 25.5, duration: .6, ease: 'power3.out' }, T.te - .05).to(mira, { x: 1, y: 2.05, duration: .6, ease: 'power3.out' }, T.te - .05); son(T.te, 'pop', 1);
  E.forEach((g, k) => tl.to(g.position, { y: k % 2 ? .3 : .22, duration: .16, ease: 'power2.out' }, T.turnos - .1 + k * .05).to(g.position, { y: 0, duration: .22, ease: 'bounce.out' }, T.turnos + .06 + k * .05));

  // ---------- 2. el calendario se deshoja ----------
  const CZ = 5, AH = 4.7, AW = 5.4, tq = T.es - .3;
  E.forEach((g, k) => tl.to(g.position, { y: -6, duration: .32, ease: 'power3.in' }, tq + k * .02).set(g, { visible: false }, tq + .5));
  tl.to(ojo, { x: 0, y: 4.6, z: CZ + 28, duration: .7, ease: 'power3.inOut' }, tq).to(mira, { x: 0, y: 2.5, z: CZ, duration: .7, ease: 'power3.inOut' }, tq); fondo('#2C4FB8', tq, .5);
  tl.to(P.G.position, { x: 2.95, z: CZ + 1.4, duration: .5, ease: 'power1.inOut' }, tq).to(P.G.position, { y: 2, duration: .2, ease: 'power2.out' }, tq).to(P.G.position, { y: 0, duration: .3, ease: 'power2.in' }, tq + .2).to(P.G.rotation, { y: -.7, duration: .3 }, tq + .2);
  const cal = new THREE.Group(); M.s.add(cal); cal.position.set(-.35, 11, CZ); const base = new THREE.Mesh(new RoundedBoxGeometry(AW + .3, AH + .5, .5, 4, .2), M.mat(C.tinta)); base.position.set(0, AH / 2 + .1, -.3); base.castShadow = true; cal.add(base);
  const hojas = HH.map((h, k) => { const tx = lienzo(THREE, 1080, 940, x => { x.fillStyle = '#fff'; x.fillRect(0, 0, 1080, 940); x.fillStyle = C.rojo; x.fillRect(0, 0, 1080, 220); x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = '900 150px NU'; x.fillText(k ? `ENERO ${2026 + k}` : 'HOY 2026', 540, 165); x.fillStyle = C.tinta; x.font = '900 520px NU'; x.fillText(`${h} h`, 540, 750); });
    const g = new THREE.Group(), m = new THREE.Mesh(new THREE.PlaneGeometry(AW, AH, 1, 1), new THREE.MeshBasicMaterial({ map: tx, side: THREE.DoubleSide })); m.position.y = -AH / 2; g.add(m); g.position.set(0, AH + .1, .1 - k * .02); m.castShadow = true; cal.add(g); return g; });
  [-1.6, 1.6].forEach(x => { const a = new THREE.Mesh(new THREE.TorusGeometry(.26, .08, 10, 24), M.mat('#C9D2EA', { roughness: .25, metalness: .4 })); a.rotation.y = Math.PI / 2; a.position.set(x, AH + .2, 0); cal.add(a); });
  tl.to(cal.position, { y: 0, duration: .5, ease: 'bounce.out' }, tq + .15).fromTo(cal.rotation, { y: -.6 }, { y: .1, duration: .7, ease: 'back.out(1.5)' }, tq + .15); son(tq + .34, 'golpe', 1); tl.to(cal.rotation, { y: -.1, duration: 6, ease: 'sine.inOut' }, tq + .9);
  [T.baja, T.h44, T.h42, T.h40].forEach((t, k) => { const g = hojas[k], l = k % 2 ? 1 : -1; tl.to(g.rotation, { x: -1.5, z: l * .5, duration: .42, ease: 'power2.in' }, t - .16).to(g.position, { x: l * 3.5, y: 13, z: 5, duration: .55, ease: 'power2.in' }, t - .08).set(g.scale, { x: .001, y: .001, z: .001 }, t + .48); son(t - .1, 'fuera', .9); son(t + .1, 'bloque', .6);
    tl.to(cal.scale, { x: 1.05, y: 1.05, duration: .08 }, t + .12).to(cal.scale, { x: 1, y: 1, duration: .3, ease: 'back.out(3)' }, t + .2); salto(P, t + .02, .6, .34); });
  tl.to(ojo, { z: CZ + 25.6, duration: T.parece - T.es - .8, ease: 'sine.inOut' }, T.es + .5);
  clave(titulo(tl, T.es, T.menos2 - .06, 'Jornada *diurna*', { y: 300, size: 116, color: '#fff' }), K); clave(titulo(tl, T.menos2, T.parece - .05, '*−2 h* cada enero', { y: 300, size: 110, color: '#fff' }), K);

  // ---------- 3. diez personas y sus horas: cada bloque son 8 h ----------
  const tp = T.parece - .15, SX = .84, px = i => (i - 4.5) * SX; fondo(C.papel, tp, .4); tl.to(cal.position, { y: -7, duration: .4, ease: 'power3.in' }, tp).to(cal.rotation, { y: 1, duration: .4 }, tp).set(cal, { visible: false }, tp + .42); tl.to(P.G.position, { y: 0, x: 0, z: 0, duration: .5, ease: 'power2.inOut' }, tp);
  titulo(tl, T.parece, T.haz - .05, '¿Parece *poco*?', { y: 300, size: 126 }); tl.to(ojo, { y: 3.4, z: 15, duration: .5, ease: 'power3.inOut' }, tp).to(mira, { y: 1.15, z: 0, duration: .5, ease: 'power3.inOut' }, tp).to(P.G.rotation, { y: 0, duration: .3 }, tp); hombros(P, T.parece, T.haz); 
  tl.to(ojo, { x: 0, y: 5.6, z: 31, duration: .8, ease: 'power3.inOut' }, T.haz - .1).to(mira, { y: 2.45, duration: .8, ease: 'power3.inOut' }, T.haz - .1).to(P.G.position, { x: px(4), duration: .4 }, T.haz);
  const G = Array.from({ length: 12 }, (_, i) => { if (i === 4) return P; const p = M.persona(i + 11); if (i > 9) viste(p, C.verde); p.G.position.set(px(i), -3, 0); return p; });
  G.forEach((p, i) => { if (i > 9) return; p.G.scale.setScalar(i === 4 ? 1 : .88); if (i === 4) { tl.to(p.G.scale, { x: .88, y: .88, z: .88, duration: .3 }, T.haz); return; } const t = T.haz + .25 + Math.abs(i - 4) * .1; tl.to(p.G.position, { y: .8, duration: .24, ease: 'power2.out' }, t).to(p.G.position, { y: 0, duration: .2, ease: 'bounce.out' }, t + .24); son(t + .1, 'pop', .5); });
  viste(P, C.verde); viste(P, '#5B7BD8'); G.forEach((p, i) => i < 10 && salto(p, T.diez + .42 + i * .04, .4, .3));
  titulo(tl, T.haz + .1, T.hoy - .12, '*10* personas', { y: 306, size: 130 }).style.setProperty('--k', C.verdeOsc);
  const BS = .58, by = f => 1.98 + f * .6, bl = M.lote(60, M.bloque(BS), M.mat('#fff', { roughness: .4 }), i => Math.floor(i / 10) % 2 ? '#2FB36A' : '#58D596');
  bl.forEach((b, j) => { const i = j % 10, f = Math.floor(j / 10), t = T.hoy - .05 + f * .22 + i * .02; Object.assign(b, { x: px(i), y: by(f) + 3, z: 0 }); tl.to(b, { s: 1, duration: .08 }, t).to(b, { y: by(f), duration: .24, ease: 'power3.in' }, t); if (i === 0) son(t + .26, 'bloque', .8); });
  const cn = contador(tl, T.hoy + .1, T.quien - .05, { color: C.tinta, size: 190 }); tl.fromTo(cn, { scale: 1 }, { scale: 1.12, duration: .1 }, T.c480 + .5).to(cn, { scale: 1, duration: .3, ease: 'back.out(2)' }, T.c480 + .6);
  tl.to(ojo, { x: -3, duration: 1.2, ease: 'sine.inOut' }, T.c480).to(ojo, { x: 2.5, duration: 3, ease: 'sine.inOut' }, T.c480 + 1.3);
  // 2030: cada quien pierde un bloque de 8 h
  const top = bl.slice(50), circ = j => { const a = j / 10 * Math.PI * 2; return [Math.cos(a) * 2.4, 5.6 + Math.sin(a) * .25]; };
  top.forEach((b, i) => { const t = T.en + .15 + i * .07; tl.set(b, { c: C.rojo }, t).to(b, { s: 1.25, duration: .1 }, t).to(b, { s: 1, duration: .2, ease: 'back.out(3)' }, t + .1); if (i % 2 === 0) son(t, 'alerta', .5);
    tl.to(b, { y: 5.9 + az(i) * .25, x: px(i) * 1.02, z: 1, rz: (az(i + 3) - .5) * .9, ry: az(i + 6) * 1.2, duration: .4, ease: 'back.out(1.6)' }, T.c400 + i * .02);
    // 80 h: se juntan al frente en dos hileras de cinco
    tl.to(b, { x: (i % 5 - 2) * 1.12, y: 4.1 + (i < 5 ? 1.12 : 0), z: 5, s: 1.75, rz: 0, ry: 0, duration: .5, ease: 'expo.out' }, T.faltan + i * .02).to(b, { s: 1.95, duration: .1 }, T.ochenta + i * .02).to(b, { s: 1.75, duration: .3, ease: 'back.out(3)' }, T.ochenta + .1 + i * .02); });
  son(T.c400, 'fuera', 1); son(T.faltan, 'fuera', .7); son(T.ochenta, 'golpe', .9);
  G.forEach((p, i) => { if (i < 10) { tl.to(p.cabeza.rotation, { x: -.45, duration: .2 }, T.c400 + .05 + i * .02).to(p.cabeza.rotation, { x: 0, duration: .25 }, T.quien); hombros(p, T.quien + i * .02, T.son); } });
  titulo(tl, T.quien, T.son - .06, '¿Quién las|*cubre*?', { y: 292, size: 118 }); son(T.quien, 'pop', 1);
  // dos personas más: 5 bloques cada una = 40 h
  const X2 = [px(10) + .1, px(11) + .1]; tl.to(ojo, { x: .85, y: 6, z: 37, duration: .7, ease: 'power3.inOut' }, T.son - .25).to(mira, { x: .85, y: 2.75, duration: .7, ease: 'power3.inOut' }, T.son - .25);
  [10, 11].forEach((i, k) => { const p = G[i]; p.G.scale.setScalar(.88); p.G.position.set(9, 0, 0); p.G.visible = false; tl.set(p.G, { visible: true }, T.son - .12).set(p.G, { visible: false }, T.o + .32); tl.to(p.G.position, { x: X2[k], duration: .55, ease: 'power2.out' }, T.son - .1 + k * .1); salto(p, T.son - .1 + k * .1, .5, .28); salto(p, T.mas + .2 + k * .1, .4, .3); });
  top.forEach((b, i) => { const k = i % 2, f = Math.floor(i / 2), t = T.son + .25 + f * .09 + k * .04; tl.to(b, { x: X2[k], y: by(f), z: 0, s: 1, duration: .38, ease: 'power3.inOut' }, t).set(b, { c: f % 2 ? '#2FB36A' : '#58D596' }, t + .38); son(t + .38, 'bloque', .6); });
  titulo(tl, T.son, T.o - .06, '*+2* personas', { y: 300, size: 134 }).style.setProperty('--k', C.verdeOsc);
  // …o un mejor rol: salen las dos y los turnos se acomodan escalonados
  [10, 11].forEach((i, k) => { tl.to(G[i].G.position, { x: 10 + k, duration: .4, ease: 'power2.in' }, T.o - .1); }); 
  tl.to(ojo, { x: 0, z: 31.5, y: 5.2, duration: .7, ease: 'power3.inOut' }, T.o - .05).to(mira, { x: 0, y: 2.45, duration: .7, ease: 'power3.inOut' }, T.o - .05);
  top.forEach((b, i) => tl.to(b, { x: 11, duration: .4, ease: 'power2.in' }, T.o - .1).set(b, { s: 0 }, T.o + .32));
  bl.slice(0, 50).forEach((b, j) => { const i = j % 10, f = Math.floor(j / 10), d = [0, .62, 1.24, .62, 0, 0, .62, 1.24, .62, 0][i], t = T.o + .15 + i * .05; tl.to(b, { y: by(f) + d, duration: .3, ease: 'back.out(2)' }, t).set(b, { c: ['#5B7BD8', C.verde, '#F2B63C'][Math.round(d / .62)] }, t + .1); if (f === 0) son(t + .1, 'pop', .6); });
  titulo(tl, T.o, T.on - .3, 'O un mejor|*rol de turnos*', { y: 292, size: 108 }).style.setProperty('--k', C.verdeOsc);

  // ---------- 4. producto y cierre ----------
  const ir = iris(tl, T.on - .46, C.verde), V = T.on; tl.set(amb, M.color(C.verde), V).set(bl, { s: 0 }, V).set(ojo, { x: 0, y: 5.4, z: 30 }, V).set(mira, { x: 0, y: 5.5 }, V); G.forEach((p, i) => { if (i < 10) { [T.cuantas, T.lleva + .2, T.guia].forEach((h, k) => salto(p, h + az(i + k * 9) * .3, .5, .34)); p.br.forEach((b, k) => tl.to(b.rotation, { z: (k ? 1 : -1) * 2.6, duration: .2 }, T.guia + az(i) * .2)); } });
  const c = tarjeta(`<h3>Rol de la semana<span>horas</span></h3>` + ['Ana R.', 'Luis M.', 'Karla P.', 'Jorge T.'].map((n, r) => `<div class="f"><div class="n">${n}</div>${[0, 1, 2, 3, 4, 5].map(d => `<div class="d" data-c="${(d + r) % 6 === 5 ? 3 : (r + (d > 2 ? 1 : 0)) % 3}"></div>`).join('')}<div class="h"></div></div>`).join(''), '.d{width:58px;height:58px;border-radius:16px;background:#E7EBF3}.h{width:120px}');
  gsap.set(c, { y: 1500, rotation: 5 }); tl.to(c, { y: 0, rotation: 0, duration: .55, ease: 'back.out(1.25)' }, T.on - .2); titulo(tl, T.on, T.cta - .2, 'Horas de|*cada quien*', { y: 292, size: 92, color: '#fff' }).classList.add('neg');
  const cs = [...c.querySelectorAll('.d')], hs = [...c.querySelectorAll('.h')], tot = [40, 40, 40, 40].map(() => ({ v: 0 }));
  cs.forEach((d, j) => { const col = ['#5B7BD8', '#2FB36A', '#F2B63C', '#E7EBF3'][+d.dataset.c]; tl.fromTo(d, { scale: .4 }, { scale: 1, backgroundColor: col, duration: .22, ease: 'back.out(2.4)' }, T.on + .45 + (j % 6) * .1 + Math.floor(j / 6) * .06); }); tot.forEach((o, r) => tl.to(o, { v: [40, 32, 40, 38][r], duration: .7, ease: 'power2.out' }, T.cuantas + r * .12)); [0, 2, 4].forEach(k => son(T.on + .5 + k * .1, 'pop', .6)); son(T.lleva, 'ding', .8);
  const fs = c.querySelectorAll('.f'); tl.to(fs[1], { backgroundColor: '#E3F7EB', borderRadius: 24, scale: 1.05, paddingLeft: 14, paddingRight: 14, duration: .3, ease: 'back.out(2)' }, T.lleva);
  cierre(tl, T.cta, T.guia, c);

  const osc = ['#fff', C.tinta, '#D92D24'], cla = [C.tinta, '#fff', '#FF8178'];
  subtitulos(tl, [['Hoy tu semana', 3], ['es de *48* horas', 6], ['Mañana', 1], ['de *46*', 4], ['Y en *2030*', 5], ['de *40*', 2], ['¿Te alcanzan los turnos?', 4], ['Es la jornada diurna', 4], ['Cada enero', 2], ['baja un escalón', 3], ['*2 horas* menos', 3], ['*44*', 3], ['*42*', 3], ['*40*', 1], ['¿Parece poco?', 2], ['Haz la cuenta', 3], ['con *10* personas', 3], ['Hoy te cubren', 3], ['*480* horas', 3], ['En 2030', 4], ['*400*', 1], ['Faltan *80* horas', 3], ['cada semana', 2], ['¿Quién las cubre?', 3], ['Son *2* personas más', 4], ['O un mejor', 3], ['rol de turnos', 3], ['CheckONOFF', 1], ['te muestra', 2], ['cuántas horas', 2], ['lleva cada quien', 3], ['', 4]], t => t > tp && t < T.on - .3 ? cla : osc);
  document.querySelectorAll('.sub').forEach(d => d.style.zIndex = 5);
  const cuadro = t => { ir(); const n = t < T.en ? bl.filter((b, j) => b.s > .5 && b.y < by(Math.floor(j / 10)) + .2).length * 8 : t < T.faltan ? 480 - 8 * top.filter(b => b.c === C.rojo).length : 80; cn.innerHTML = t < T.faltan ? `${n} h` : '<b>−80 h</b>'; tot.forEach((o, r) => hs[r].textContent = `${Math.round(o.v)} h`); };
  return { tl, cuadro, dibuja: M.dibuja, dur, sfx };
}
