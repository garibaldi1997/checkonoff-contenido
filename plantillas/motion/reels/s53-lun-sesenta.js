// "Desde este viernes, tu empresa genera 60 horas extra a la semana. Y nadie trabajó más."
import { mundo, titulo, subtitulos, at, son, sfx, az, C, palabras } from '../mundo.js';
export default async function () {
  const M = await mundo({ fov: 30 }), { ojo, mira, amb } = M, tl = gsap.timeline({ paused: true });
  const T = {
    nadie: at('Y'), como: at('Cómo'), tienes: at('Tienes'), treinta: at('treinta', 0), ocho: at('Ocho'), lunes: at('lunes', 0), sabado: at('sábado'), n48: at('cuarenta', 0),
    desde: at('Pero'), maximo: at('máximo'), n46: at('cuarenta', 1), sobran: at('Sobran'), cada: at('Por'), t30: at('Treinta', 1), s60: at('sesenta', 1), semana: at('cada', 1),
    cuanto: at('Y', 1) , salario: at('salario'), doble: at('doble'), n125: at('ciento'), siete: at('siete'), salida: at('salida') - .15, ajusta: at('Ajusta'), l4: at('lunes', 1), on: at('CheckONOFF'), quien: at('quién'), n46b: at('cuarenta', 2), cta: at('Escríbenos'), guia: at('GUÍA'),
  };
  T.cuanto = at('cuánto') - .16;
  const dur = palabras.at(-1).t + palabras.at(-1).d + 1.5;
  const fondo = (hex, t, d = .45) => tl.to(amb, { ...M.color(hex), duration: d, ease: 'power2.inOut' }, t);
  Object.assign(amb, M.color(C.papel));

  // ---------- la plantilla: 30 personas ----------
  const G = [], SEP = 1.38;
  for (let i = 0; i < 30; i++) { const p = M.persona(i), cx = i % 5 - 2, f = Math.floor(i / 5); p.x = cx * SEP + (f % 2 ? .35 : -.35) * .6; p.z = 3 - f * 1.55; p.d = Math.hypot(cx, f); p.G.position.set(p.x, 0, p.z); p.G.rotation.y = (az(i) - .5) * .5; G.push(p); }
  const H = G[2]; // quien protagoniza
  const salto = (p, t, h = .5, d = .34) => { tl.to(p.G.position, { y: `+=${h}`, duration: d / 2, ease: 'power2.out' }, t).to(p.G.position, { y: `-=${h}`, duration: d / 2, ease: 'power2.in' }, t + d / 2).to(p.cuerpo.scale, { y: .86, x: 1.09, z: 1.09, duration: .06 }, t + d).to(p.cuerpo.scale, { y: 1, x: 1, z: 1, duration: .24, ease: 'back.out(2.5)' }, t + d + .06); };

  // ---------- 1. gancho: +60 h cae detrás del equipo ----------
  const n60 = M.texto3d('+60 h', 3.0, .95, C.rojo); n60.position.set(0, 0, -7.6); const e60 = 8.9 / n60.ancho; n60.scale.setScalar(e60);
  Object.assign(ojo, { x: 0, y: 6.4, z: 29.5 }); Object.assign(mira, { x: 0, y: 1.3, z: -1 });
  // cuadro 0 ya se entiende; el número rebota al inicio
  tl.fromTo(n60.position, { y: 2.35 }, { y: 1.75, duration: .2, ease: 'power3.in' }, .1).to(n60.scale, { y: e60 * .82, duration: .07 }, .32).to(n60.scale, { y: e60, duration: .5, ease: 'elastic.out(1,.5)' }, .39); son(.32, 'golpe', 1);
  G.forEach((p, i) => salto(p, .34 + (5 - Math.floor(i / 5)) * .035 + az(i) * .04, .55));
  tl.to(ojo, { z: 27.5, y: 5.6, duration: T.nadie - .1, ease: 'sine.inOut' }, 0);
  titulo(tl, 0, T.nadie - .02, '*Horas extra*|desde este viernes', { y: 292, size: 96 });
  // al decir la cifra, late y el equipo brinca en ola
  const v60 = at('sesenta', 0); tl.to(n60.scale, { x: e60 * 1.09, y: e60 * 1.09, z: e60 * 1.09, duration: .12, ease: 'power2.out' }, v60).to(n60.scale, { x: e60, y: e60, z: e60, duration: .4, ease: 'back.out(3)' }, v60 + .12); son(v60, 'golpe', .7);
  G.forEach((p, i) => salto(p, v60 + .05 + (i % 5) * .07, .45));
  titulo(tl, T.nadie, T.como - .03, 'Y nadie|trabajó *más*', { y: 300, size: 104 });
  // se voltean a ver y levantan los hombros
  G.forEach((p, i) => { const l = i % 2 ? 1 : -1, t = T.nadie + az(i + 9) * .25; tl.to(p.cabeza.rotation, { y: l * .85, duration: .22, ease: 'power3.out' }, t).to(p.cabeza.rotation, { y: -l * .7, duration: .26, ease: 'power2.inOut' }, t + .55).to(p.cabeza.rotation, { y: 0, x: 0, duration: .25 }, T.tienes);
    p.br.forEach((b, k) => tl.to(b.rotation, { z: (k ? 1 : -1) * 1.5, duration: .2, ease: 'back.out(2)' }, T.como - .12).to(b.rotation, { z: (k ? 1 : -1) * .22, duration: .22 }, T.tienes)); });
  titulo(tl, T.como - .02, T.tienes - .02, '¿*Cómo*?', { y: 300, size: 190 }); son(T.como - .02, 'pop', 1);
  tl.to(ojo, { z: 21, y: 4.4, duration: .55, ease: 'power3.out' }, T.como - .1).to(mira, { y: .75, z: 1, duration: .55, ease: 'power3.out' }, T.como - .1);
  tl.to(n60.position, { y: -5, duration: .3, ease: 'power3.in' }, T.como - .32);

  // ---------- 2. treinta personas: ola ----------
  tl.to(ojo, { y: 10.5, z: 28, duration: .7, ease: 'power3.out' }, T.tienes - .05).to(mira, { y: .1, z: -.6, duration: .7, ease: 'power3.out' }, T.tienes - .05);
  G.forEach((p, i) => { salto(p, T.treinta - .12 + p.d * .06, .8, .36); if (i % 5 === 0) son(T.treinta - .1 + i * .012, 'pop', .5); });
  titulo(tl, T.treinta - .1, T.ocho - .1, '*30* personas', { y: 310, size: 118, color: C.tinta }).style.setProperty('--k', C.verdeOsc);

  // ---------- 3. la semana se arma con bloques: 8 por día, 6 días ----------
  const Z = 11, P = .74, muro = M.lote(48, M.bloque(.68), M.mat('#ffffff', { roughness: .4 }), i => i >= 46 ? '#35C07A' : (Math.floor(i / 8) % 2 ? '#35C07A' : '#58D596'));
  const mx = i => (i % 8 - 3.5) * P, my = i => Math.floor(i / 8) * P + .36;
  const filas = [T.ocho - .02]; for (let k = 1; k < 6; k++) filas.push(T.lunes + (T.sabado + .28 - T.lunes) * k / 5);
  tl.to(ojo, { x: 0, y: 3.6, z: Z + 30, duration: .75, ease: 'power3.inOut' }, T.ocho - .55).to(mira, { x: 0, y: 2.4, z: Z, duration: .75, ease: 'power3.inOut' }, T.ocho - .55);
  fondo(C.navy, T.ocho - .5, .5); tl.to(amb, { cerca: 31, lejos: 40, duration: .5 }, T.ocho - .5);
  tl.to(H.G.position, { x: 0, z: Z, duration: .5, ease: 'power2.inOut' }, T.ocho - .55).to(H.G.position, { y: 2.4, duration: .25, ease: 'power2.out' }, T.ocho - .55).to(H.G.position, { y: 0, duration: .25, ease: 'power2.in' }, T.ocho - .3).to(H.G.rotation, { y: 0, duration: .3 }, T.ocho - .5);
  muro.forEach((b, i) => { const f = Math.floor(i / 8), t = filas[f] + (i % 8) * .016; Object.assign(b, { x: mx(i), y: my(i) + 1.1, z: Z, rx: -.9 }); tl.to(b, { s: 1, duration: .16, ease: 'back.out(1.8)' }, t).to(b, { y: my(i), rx: 0, duration: .2, ease: 'power3.in' }, t); });
  filas.forEach((t, f) => { son(t + .2, 'bloque', .8); tl.to(H.G.position, { y: f * P + 1.75, duration: .15, ease: 'power2.out' }, t).to(H.G.position, { y: (f + 1) * P + .02, duration: .15, ease: 'power2.in' }, t + .15); });
  const dias = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'].map((d, f) => { const e = document.createElement('div'); e.className = 'titulo'; e.textContent = d; e.style.cssText = 'font-size:38px;color:#A9C1FF;width:90px;text-align:right'; document.getElementById('dom').append(e); gsap.set(e, { opacity: 0 }); tl.to(e, { opacity: 1, duration: .15 }, filas[f] + .1).to(e, { opacity: 0, duration: .15 }, T.sobran - .1); return e; });
  const cont = document.createElement('div'); cont.className = 'titulo'; cont.style.cssText = 'top:300px;left:140px;width:800px;font-size:170px;color:#fff'; document.getElementById('dom').append(cont); gsap.set(cont, { opacity: 0 });
  tl.to(cont, { opacity: 1, duration: .12 }, T.ocho).to(cont, { opacity: 0, filter: 'blur(10px)', duration: .16 }, T.desde + .3); tl.fromTo(cont, { scale: 1 }, { scale: 1.14, duration: .1, ease: 'power2.out' }, T.n48).to(cont, { scale: 1, duration: .3, ease: 'back.out(2)' }, T.n48 + .1); son(T.n48, 'golpe', .6);

  // ---------- 4. el límite de 46 aprieta el muro ----------
  titulo(tl, T.maximo - .05, T.sobran - .06, 'Máximo *46 h*', { y: 312, size: 124, color: '#fff' }).style.setProperty('--k', '#6BE3A2');
  tl.to(ojo, { y: 4.4, z: Z + 28.5, duration: 1.1, ease: 'power2.inOut' }, T.desde).to(mira, { y: 2.25, duration: 1.1, ease: 'power2.inOut' }, T.desde);
  tl.to(H.G.position, { x: -1.5, duration: .3, ease: 'power2.inOut' }, T.maximo - .1); salto(H, T.maximo - .1, .45, .3);
  [46, 47].forEach((i, k) => { const b = muro[i]; b.c = '#35C07A'; tl.set(b, { c: C.rojo }, T.n46 + .02 + k * .06).to(b, { s: 1.16, duration: .1, ease: 'power2.out' }, T.n46 + .02 + k * .06).to(b, { s: 1, duration: .25, ease: 'back.out(3)' }, T.n46 + .12 + k * .06); son(T.n46 + k * .08, 'alerta', .7);
    // salen disparados al frente
    tl.to(b, { x: k ? 1.0 : -1.0, y: 2.7, z: Z + 5, s: 2.05, ry: k ? -.4 : .4, rx: .2, duration: .5, ease: 'expo.out' }, T.sobran - .06 + k * .07); });
  son(T.sobran - .06, 'fuera', 1);
  tl.to(H.cabeza.rotation, { x: -.35, y: .5, duration: .25, ease: 'power3.out' }, T.n46).to(H.cabeza.rotation, { x: 0, y: 0, duration: .25 }, T.cada);
  H.br.forEach((b, k) => tl.to(b.rotation, { z: (k ? 1 : -1) * 2.5, duration: .2, ease: 'back.out(2)' }, T.sobran).to(b.rotation, { z: (k ? 1 : -1) * .22, duration: .25 }, T.cada));
  titulo(tl, T.sobran, T.cada - .02, 'Sobran *2 horas*', { y: 312, size: 118, color: '#fff' }).style.setProperty('--k', '#FF7A70');

  // ---------- 5. por cada persona: todas traen dos ----------
  muro.forEach((b, i) => { if (i < 46) tl.to(b, { y: '-=5.5', duration: .4, ease: 'power3.in' }, T.cada - .25 + (45 - i) * .002); });
  const rojos = M.lote(60, M.bloque(.42), M.mat(C.rojo, { roughness: .38 }));
  tl.to(H.G.position, { x: H.x, z: H.z, duration: .5, ease: 'power2.inOut' }, T.cada - .2).to(H.G.position, { y: 0, duration: .5, ease: 'power2.in' }, T.cada - .2);
  tl.to(ojo, { y: 10.5, z: 28, duration: .8, ease: 'power3.inOut' }, T.cada - .28).to(mira, { y: .4, z: -.6, duration: .8, ease: 'power3.inOut' }, T.cada - .28);
  fondo(C.papel, T.cada - .15, .4); tl.to(amb, { cerca: 60, lejos: 120, duration: .3 }, T.cada - .15);
  [46, 47].forEach((i, k) => tl.to(muro[i], { x: H.x + (k ? .24 : -.24), y: 2.25, z: H.z, s: .62, rx: 0, ry: 0, duration: .55, ease: 'power3.inOut' }, T.cada - .1).to(muro[i], { s: 0, duration: .01 }, T.cada + .46));
  rojos.forEach((b, j) => { const p = G[Math.floor(j / 2)], t = T.cada + .4 + p.d * .11; Object.assign(b, { x: p.x + (j % 2 ? .25 : -.25), y: 2.9, z: p.z }); tl.to(b, { s: 1, duration: .2, ease: 'back.out(2.4)' }, t).to(b, { y: 2.2, duration: .22, ease: 'bounce.out' }, t); if (j % 6 === 0) son(t, 'pop', .6); });
  G.forEach(p => tl.to(p.cuerpo.scale, { y: .9, x: 1.06, z: 1.06, duration: .07 }, T.cada + .52 + p.d * .11).to(p.cuerpo.scale, { y: 1, x: 1, z: 1, duration: .25, ease: 'back.out(2)' }, T.cada + .59 + p.d * .11));
  titulo(tl, T.cada - .02, T.s60 - .1, '2 por *persona*', { y: 306, size: 112 });

  // ---------- 6. los 60 bloques vuelan a una torre ----------
  const Q = .74, TZ = 8.5; rojos.forEach((b, j) => { const n = 59 - j, cx = n % 4, cz = Math.floor(n / 4) % 3, cy = Math.floor(n / 12), t = T.s60 - .28 + n * .013;
    tl.to(b, { x: (cx - 1.5) * Q, z: TZ + (cz - 1) * Q, duration: .42, ease: 'power2.inOut' }, t).to(b, { y: 5.6 + az(j) * .8, s: 1.45, rx: (az(j + 5) - .5) * 3, ry: (az(j + 8) - .5) * 3, duration: .22, ease: 'power2.out' }, t).to(b, { y: cy * Q + .33, s: 1.6, rx: 0, ry: 0, duration: .2, ease: 'power3.in' }, t + .22); if (n % 5 === 0) son(t + .42, 'bloque', .5 + n / 120); });
  tl.to(ojo, { y: 5.2, z: TZ + 24, duration: 1.1, ease: 'power3.inOut' }, T.s60 - .35).to(mira, { y: 1.75, z: TZ, duration: 1.1, ease: 'power3.inOut' }, T.s60 - .35);
  const cont2 = cont.cloneNode(); cont2.style.color = C.tinta; cont2.style.top = '296px'; cont2.style.fontSize = '190px'; document.getElementById('dom').append(cont2); gsap.set(cont2, { opacity: 0 }); tl.to(cont2, { opacity: 1, duration: .1 }, T.s60 - .08).to(cont2, { opacity: 0, filter: 'blur(10px)', duration: .16 }, T.cuanto - .18);
  tl.to(ojo, { x: 7, duration: 1.4, ease: 'sine.inOut' }, T.s60 + .7);

  // ---------- 7. ¿cuánto cuesta? cada bloque se vuelve dinero ----------
  fondo(C.rojo, T.cuanto - .1, .3); G.forEach(p => tl.to(p.G.position, { y: -3, duration: .3, ease: 'power2.in' }, T.cuanto - .2 + p.d * .015)); son(T.cuanto - .1, 'fuera', .7);
  rojos.forEach((b, j) => { b.c = C.rojo; });
  const moneda = M.lote(60, monedaGeo(M), monedaMat(M));
  titulo(tl, T.cuanto, T.salario - .1, '¿Y cuánto|*cuesta*?', { y: 300, size: 136, color: '#fff' }).style.setProperty('--k', '#0B1330');
  titulo(tl, T.salario, T.doble - .12, 'Salario|*$500* al día', { y: 306, size: 116, color: '#fff' }).style.setProperty('--k', '#0B1330');
  titulo(tl, T.doble - .02, T.siete - .3, 'Hora doble:|*$125*', { y: 300, size: 124, color: '#fff' }).style.setProperty('--k', '#0B1330');
  rojos.forEach((b, j) => { const t = T.cuanto + .02 + (59 - j) * .012; tl.to(b, { s: 0, duration: .14, ease: 'power2.in' }, t); const m = moneda[j]; tl.set(m, { x: 0 }, 0); });
  // las monedas nacen donde estaba cada bloque y al final giran hacia cámara
  moneda.forEach((m, j) => { const n = 59 - j, cx = n % 4, cz = Math.floor(n / 4) % 3, cy = Math.floor(n / 12), t = T.cuanto + .08 + n * .012;
    Object.assign(m, { x: (cx - 1.5) * Q, y: cy * Q + .4, z: TZ + (cz - 1) * Q, rx: Math.PI / 2, ry: 0 });
    tl.to(m, { s: 1, duration: .25, ease: 'back.out(2)' }, t).fromTo(m, { ry: 0 }, { ry: Math.PI * 2, duration: .6, ease: 'power3.out' }, t); if (n % 6 === 0) son(t, 'moneda', .5);
    // explotan hacia arriba y llueven alrededor de la cifra
    const a = az(j + 21) * Math.PI * 2, R = 1.2 + az(j + 33) * 2.6, t2 = T.siete - .16 + az(j) * .16, fx = Math.cos(a) * R, fz = TZ + Math.sin(a) * 2.6 - .4;
    tl.to(m, { x: fx, z: fz, duration: 1.05, ease: 'power1.out' }, t2).to(m, { y: 6.5 + az(j + 4) * 3.5, duration: .42, ease: 'power2.out' }, t2).to(m, { y: .12 + az(j + 7) * .1, duration: .6, ease: 'bounce.out' }, t2 + .42).to(m, { rx: Math.PI * 4 + (az(j + 2) - .5) * .5, ry: az(j) * 5, duration: 1.0, ease: 'power2.out' }, t2); if (j % 7 === 0) son(t2 + .75 + az(j) * .3, 'moneda', .8); });
  // una moneda sale al frente: eso cuesta UNA hora
  const una = moneda[0]; tl.to(una, { x: 1.2, y: 2.35, z: TZ + 5, s: 4, duration: .5, ease: 'expo.out' }, T.doble - .1).to(una, { ry: Math.PI * 4 + .12, duration: .75, ease: 'expo.out' }, T.doble - .1).to(una, { s: 4.5, duration: .1 }, T.n125).to(una, { s: 4, duration: .3, ease: 'back.out(3)' }, T.n125 + .1).to(una, { s: 1, duration: .3 }, T.siete - .1); son(T.doble - .1, 'fuera', .6); son(T.n125, 'moneda', 1);
  G.length && rojos.length && moneda.slice(1).forEach((m, j) => tl.to(m, { ry: Math.PI * 4, duration: .6, ease: 'power2.inOut' }, T.salario + .1 + Math.floor(j / 12) * .1)); son(T.salario + .2, 'moneda', .5);
  tl.to(ojo, { x: 4, y: 4.6, z: TZ + 21, duration: T.siete - T.cuanto - .3, ease: 'sine.inOut' }, T.cuanto);
  const peso = M.texto3d('$7,500', 1.42, .6, '#FFFFFF'); const eP = 5.3 / peso.ancho; peso.scale.setScalar(eP); peso.position.set(0, -4, TZ + .6); tl.to(peso.position, { y: 1.55, duration: .55, ease: 'back.out(1.5)' }, T.siete - .1);
  tl.fromTo(peso.rotation, { y: -1.1 }, { y: 0, duration: .8, ease: 'expo.out' }, T.siete - .1); son(T.siete - .08, 'golpe', 1);
  tl.to(ojo, { x: 0, y: 5, z: TZ + 24, duration: .6, ease: 'power3.out' }, T.siete - .15).to(ojo, { z: TZ + 22.2, duration: 2, ease: 'sine.out' }, T.siete + .45);
  titulo(tl, T.siete - .05, T.salida - .12, 'cada *semana*', { y: 330, size: 124, color: '#fff' }).style.setProperty('--k', '#0B1330');

  // ---------- 8. la salida: el verde entra desde la cifra ----------
  const iris = document.createElement('div'); iris.id = 'iris'; iris.style.cssText = `position:absolute;inset:0;background:${C.verde};clip-path:circle(0px at 540px 900px)`; document.getElementById('dom').append(iris);
  const io = { r: 0 }; tl.to(io, { r: 1300, duration: .42, ease: 'power3.in' }, T.salida - .3); son(T.salida - .25, 'fuera', .9);
  const V = T.salida + .16; // el 3D cambia debajo del iris y el equipo regresa contento
  tl.set(amb, { ...M.color(C.verde), cerca: 60, lejos: 120 }, V).set(io, { r: 0 }, V + .04).set(ojo, { x: 0, y: 7.5, z: 30 }, V).set(mira, { x: 0, y: 4.9, z: 0 }, V).set(peso.position, { y: -9 }, V);
  tl.set(moneda, { s: 0 }, V);
  G.forEach((p, i) => { const t = V + .06 + p.d * .035; tl.to(p.G.position, { y: .9, duration: .24, ease: 'power2.out' }, t).to(p.G.position, { y: 0, duration: .2, ease: 'power2.in' }, t + .24);
    [T.ajusta + .7, T.l4 + .35, T.n46b + .35, T.guia].forEach((h, k) => { salto(p, h + az(i + k * 31) * .3, .55, .36); });
    p.br.forEach((b, k) => tl.to(b.rotation, { z: (k ? 1 : -1) * 2.6, duration: .2, ease: 'back.out(2)' }, T.n46b + .3 + az(i) * .2)); });
  titulo(tl, T.salida, T.ajusta - .05, '¿La *salida*?', { y: 480, size: 150, color: '#fff' }).classList.add('neg');
  // el horario del sábado pierde dos horas
  const card = document.createElement('div'); card.id = 'card'; card.innerHTML = `<style>#card,#card *{font-family:Inter;letter-spacing:-.01em}#card{position:absolute;left:150px;top:512px;width:780px;background:#fff;border-radius:44px;padding:40px 44px 30px;color:#0B1330;z-index:3;box-shadow:0 40px 80px rgba(6,40,24,.35)}#card h3{font-size:44px;font-weight:800;margin-bottom:20px;display:flex;justify-content:space-between;align-items:baseline}#card h3 span{font-size:32px;font-weight:600;color:#5a6684}.fila{display:flex;align-items:center;gap:22px;height:104px;border-top:2px solid #E7EBF3}.ini{width:66px;height:66px;border-radius:50%;color:#fff;font-size:28px;font-weight:800;display:flex;align-items:center;justify-content:center}.nom{font-size:37px;font-weight:700;width:205px}.bar{position:relative;flex:1;height:22px;border-radius:11px;background:#E7EBF3;}.bar em{position:absolute;left:88%;top:-9px;width:5px;height:40px;border-radius:3px;background:#0B1330}.bar u{display:block;height:100%;border-radius:11px;transform-origin:0 50%}.hh{width:118px;text-align:right;font-size:42px;font-weight:800;font-variant-numeric:tabular-nums}</style><h3>Horas de la semana<span>máx. 46</span></h3>` + [['Ana R.', '#5B7BD8'], ['Luis M.', '#137A43'], ['Karla P.', '#0E1A45'], ['Jorge T.', '#B5622F']].map(([n, c]) => `<div class="fila"><div class="ini" style="background:${c}">${n[0]}${n.split(' ')[1][0]}</div><div class="nom">${n}</div><div class="bar"><u></u><em></em></div><div class="hh"></div></div>`).join('');
  document.getElementById('dom').append(card); gsap.set(card, { y: 1500, rotation: 5 }); tl.to(card, { y: 0, rotation: 0, duration: .6, ease: 'back.out(1.25)' }, T.ajusta - .22); son(T.ajusta - .15, 'fuera', .6);
  titulo(tl, T.ajusta, T.on - .08, 'Ajusta antes del|*lunes 4*', { y: 292, size: 88, color: '#fff' }).classList.add('neg');
  titulo(tl, T.on, T.cta - .16, 'Ves quién pasa|de *46 h*', { y: 292, size: 88, color: '#fff' }).classList.add('neg');
  const hs = [48, 48, 48, 48].map((h, i) => { const o = { h, f: 0 }; const t = [T.ajusta + .35, T.l4 - .1, T.l4 + .3, T.n46b - .05][i]; tl.to(o, { h: 46, duration: .4, ease: 'power2.inOut' }, t); son(t + .35, 'ding', .6); return o; });
  const fs = card.querySelectorAll('.fila'); tl.to(fs[3], { backgroundColor: '#FFE9E7', duration: .15 }, T.on).to(fs[3], { scale: 1.06, borderRadius: 24, paddingLeft: 16, paddingRight: 16, duration: .3, ease: 'back.out(2)' }, T.quien - .05).to(fs[3], { backgroundColor: '#E3F7EB', duration: .2 }, T.n46b + .3);

  // ---------- 9. cierre ----------
  const fin = document.createElement('div'); fin.innerHTML = `<div id="lg"><img src="lib/logo.png"></div><div id="es">Escríbenos</div><div id="gu">GUÍA</div><div id="wa">al WhatsApp<br><span>+52 440 180 2213</span></div>`; fin.id = 'fin';
  const st = document.createElement('style'); st.textContent = `#fin{position:absolute;inset:0;text-align:center;color:#fff;z-index:4;font-weight:900}#fin>div{position:absolute;left:120px;width:840px}#lg{top:330px}#lg img{width:270px}#es{top:610px;font-size:92px}#gu{top:738px;font-size:236px;line-height:1.05;color:#0B1330;letter-spacing:-.02em}#wa{top:1010px;font-size:60px;line-height:1.2}#wa span{font-size:78px}`; document.head.append(st); document.getElementById('dom').append(fin);
  gsap.set(fin, { autoAlpha: 0 }); tl.to(card, { y: -1500, rotation: -4, duration: .36, ease: 'power3.in' }, T.cta - .34).set(fin, { autoAlpha: 1 }, T.cta - .06);
  gsap.set('#lg', { scale: 0, rotation: -25 }); gsap.set('#es', { opacity: 0, y: 40 }); gsap.set('#gu', { scale: 0 }); gsap.set('#wa', { opacity: 0, y: 40 });
  tl.to('#lg', { scale: 1, rotation: 0, duration: .55, ease: 'back.out(1.7)' }, T.cta - .05).to('#es', { opacity: 1, y: 0, duration: .3, ease: 'expo.out' }, T.cta + .05).to('#gu', { scale: 1, duration: .45, ease: 'back.out(1.9)' }, T.guia - .06).to('#wa', { opacity: 1, y: 0, duration: .35, ease: 'expo.out' }, T.guia + .3); son(T.guia - .05, 'golpe', .8); son(T.guia + .3, 'ding', 1);

  const claro = [C.tinta, '#fff', '#FF8178'], osc = ['#fff', C.tinta, '#D92D24'];
  subtitulos(tl, [
    ['Desde este viernes', 3], ['tu empresa genera', 3], ['*60* horas *extra*', 3], ['a la semana', 3], ['Y nadie', 2], ['trabajó más', 2], ['¿Cómo?', 1],
    ['Tienes *30* personas', 3], ['*8* horas', 2], ['de lunes a sábado', 4], ['*48*', 3],
    ['Pero desde el', 3], ['*1 de enero*', 3], ['el máximo', 2], ['de la jornada diurna', 4], ['es *46*', 4], ['Sobran *2* horas', 3], ['por cada persona', 3],
    ['30 personas', 2], ['*60* horas *extra*', 3], ['cada semana', 2], ['¿Y cuánto cuesta?', 3], ['Con un salario', 3], ['de $500 diarios', 4], ['la hora doble', 3], ['son $125', 3], ['Son *$7,500*', 5], ['a la semana', 3],
    ['¿La salida?', 2], ['Ajusta los horarios', 3], ['antes del *lunes 4*', 4], ['CheckONOFF', 1], ['te muestra', 2], ['quién pasa de *46*', 6], ['', 4],
  ], t => t < T.ocho - .3 ? claro : t < T.cada - .05 ? osc : t < T.cuanto - .1 ? claro : osc);
  document.querySelectorAll('.sub').forEach(d => d.style.zIndex = 5);

  function cuadro(t) {
    iris.style.clipPath = `circle(${io.r}px at 540px 900px)`;
    const n = muro.filter(b => b.s > .5).length; cont.textContent = `${n} h`;
    dias.forEach((e, f) => { const [px, py] = M.aPantalla(-4 * P, f * P + .36, Z + .3); e.style.left = px - 108 + 'px'; e.style.top = py - 20 + 'px'; });
    const m = rojos.filter(b => b.s > 1.2).length; cont2.textContent = t < T.cuanto ? `${Math.min(60, m)} h` : '60 h';
    hs.forEach((o, i) => { const v = Math.round(o.h), ok = v <= 46, u = fs[i].querySelector('u'), h = fs[i].querySelector('.hh'); u.style.width = `${88 + (o.h - 46) * 6}%`; u.style.background = ok ? C.verde : C.rojo; h.textContent = `${v} h`; h.style.color = ok ? C.verdeOsc : '#D92D24'; });
  }
  return { tl, cuadro, dibuja: M.dibuja, dur, sfx };
}
import { THREE } from '../mundo.js';
function monedaGeo() { return new THREE.CylinderGeometry(.36, .36, .11, 36); }
function monedaMat(M) { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#F6C445'; x.fillRect(0, 0, 256, 256); x.strokeStyle = '#D79A1E'; x.lineWidth = 14; x.beginPath(); x.arc(128, 128, 98, 0, 7); x.stroke(); x.fillStyle = '#B97A0C'; x.font = '900 170px NU'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.translate(128, 138); x.fillText('$', 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.center.set(.5, .5); t.rotation = Math.PI / 2; const k = M.mat('#fff', { map: t, roughness: .35 }); return [M.mat('#E3A92C', { roughness: .35 }), k, k]; }
