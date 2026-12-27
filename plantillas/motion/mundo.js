// Motor de reels v3 (GSAP + Three.js): todo es función del tiempo; render(t) dibuja cualquier cuadro.
import * as THREE from 'three';
import { TTFLoader } from './lib/TTFLoader.js';
import { Font } from './lib/FontLoader.js';
import { TextGeometry } from './lib/TextGeometry.js';
import { RoundedBoxGeometry } from './lib/RoundedBoxGeometry.js';
import { RoomEnvironment } from './lib/RoomEnvironment.js';
export { THREE };
export const C = { papel: '#F3F1EA', navy: '#0E1A45', verde: '#2FB36A', verdeOsc: '#137A43', rojo: '#EE4037', blanco: '#FFFFFF', tinta: '#0B1330' };
// azar con semilla: nunca Math.random, los cuadros se dibujan en desorden
export const az = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const palabras = window.WORDS;
export const at = (w, n = 0) => {
  const m = palabras.filter(x => x.w.toLowerCase() === w.toLowerCase());
  if (!m[n]) throw new Error(`"${w}" #${n} no está en el guion`);
  return m[n].t;
};
export const sfx = []; export const son = (t, tipo, v = 1) => sfx.push({ t: +t.toFixed(3), tipo, v });

export async function mundo({ fov = 30 } = {}) {
  const r = new THREE.WebGLRenderer({ canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true });
  r.setSize(1080, 1920, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
  r.toneMapping = THREE.NoToneMapping; r.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 1, 0), .02)]; // nada se ve debajo del piso
  const s = new THREE.Scene(), cam = new THREE.PerspectiveCamera(fov, 1080 / 1920, .1, 300);
  s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .55;
  const sol = new THREE.DirectionalLight('#fff4e2', 2.1); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.radius = 5; sol.shadow.bias = -.0006; sol.shadow.normalBias = .03;
  Object.assign(sol.shadow.camera, { left: -11, right: 11, top: 13, bottom: -11, near: 1, far: 60 }); s.add(sol, sol.target);
  s.add(new THREE.HemisphereLight('#ffffff', '#c9d2ea', .75));
  // piso sin costura: solo recibe sombra, el color es el del fondo
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ color: '#0a1230', opacity: .24 })); piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; s.add(piso);
  const amb = { r: 0, g: 0, b: 0, cerca: 60, lejos: 120 }; s.background = new THREE.Color(); s.fog = new THREE.Fog('#fff', 60, 120);
  const color = hex => { const c = new THREE.Color(hex); return { r: c.r, g: c.g, b: c.b }; };
  const mira = { x: 0, y: 0, z: 0 }, ojo = { x: 0, y: 5, z: 30, giro: 0 };
  const font = await new Promise((ok, no) => new TTFLoader().load('./lib/nunito_900.ttf', j => ok(new Font(j)), undefined, no));
  const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .48, metalness: 0, ...o });
  const lotes = [];
  // muchos objetos iguales, cada uno con su propio {x,y,z,s,rx,ry,rz}
  function lote(n, geo, material, colores) {
    const m = new THREE.InstancedMesh(geo, material, n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
    const it = Array.from({ length: n }, (_, i) => ({ x: 0, y: 0, z: 0, s: 0, rx: 0, ry: 0, rz: 0, c: colores ? colores(i) : null }));
    s.add(m); lotes.push([m, it]); return it;
  }
  const bloqueRect = (w, h, p, r = .07) => new RoundedBoxGeometry(w, h, p, 4, Math.min(r, p * .45));
  const bloque = (t = .72) => new RoundedBoxGeometry(t, t, t, 4, t * .16);
  function texto3d(str, alto, prof, c) {
    const g = new TextGeometry(str, { font, size: alto, depth: prof, curveSegments: 8, bevelEnabled: true, bevelThickness: alto * .07, bevelSize: alto * .045, bevelSegments: 5 });
    g.computeBoundingBox(); const b = g.boundingBox; g.translate(-(b.min.x + b.max.x) / 2, -b.min.y, -prof / 2);
    const m = new THREE.Mesh(g, mat(c, { roughness: .32 })); m.castShadow = m.receiveShadow = true; const G = new THREE.Group(); G.add(m); G.ancho = b.max.x - b.min.x; s.add(G); return G;
  }
  // persona REAL: recorte de foto (recortar.py) de pie en el mundo 3D, con sombra; el origen queda en la base
  async function gente(url, alto) {
    const tx = await new THREE.TextureLoader().loadAsync(url); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
    const w = alto * tx.image.width / tx.image.height, g = new THREE.PlaneGeometry(w, alto); g.translate(0, alto / 2, 0);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: tx, transparent: true, alphaTest: .04, side: THREE.DoubleSide, fog: false })); m.castShadow = true;
    m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tx, alphaTest: .5, side: THREE.DoubleSide });
    const G = new THREE.Group(); G.add(m); G.ancho = w; s.add(G); return G;
  }
  const gC = new THREE.CapsuleGeometry(.36, .52, 8, 20), gH = new THREE.SphereGeometry(.31, 24, 18), gP = new THREE.SphereGeometry(.335, 24, 14, 0, Math.PI * 2, 0, Math.PI * .5), gO = new THREE.SphereGeometry(.042, 8, 8), gB = new THREE.CapsuleGeometry(.1, .38, 6, 10), gS = new THREE.TorusGeometry(.075, .016, 6, 14, Math.PI);
  const PIEL = ['#C98B62', '#A9693F', '#E0AC82', '#8A5532', '#BE7E52'], ROPA = [C.verde, C.navy, '#FFFFFF', '#5B7BD8', '#8FD3AE'], PELO = ['#1d1512', '#2b1c14', '#120f12', '#4a3020'];
  function persona(i) {
    const G = new THREE.Group(), cuerpo = new THREE.Group(), cabeza = new THREE.Group();
    const add = (p, g, c, x, y, z) => { const m = new THREE.Mesh(g, mat(c, { roughness: .6 })); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; p.add(m); return m; };
    const ropa = ROPA[Math.floor(az(i + 3) * 5)], piel = PIEL[Math.floor(az(i + 40) * 5)];
    add(cuerpo, gC, ropa, 0, .62, 0);
    const br = [-1, 1].map(k => { const g = new THREE.Group(); g.position.set(k * .4, .92, 0); add(g, gB, ropa, 0, -.22, 0); g.rotation.z = k * .22; cuerpo.add(g); return g; });
    cabeza.position.y = 1.42; add(cabeza, gH, piel, 0, 0, 0); const p = add(cabeza, gP, PELO[Math.floor(az(i + 77) * 4)], 0, .03, -.03); p.rotation.x = -.3;
    add(cabeza, gO, '#14110f', -.1, .02, .29); add(cabeza, gO, '#14110f', .1, .02, .29);
    const bo = new THREE.Mesh(gS, mat('#5a2a22')); bo.position.set(0, -.07, .285); bo.rotation.z = Math.PI; cabeza.add(bo);
    cuerpo.add(cabeza); G.add(cuerpo); s.add(G); return { G, cuerpo, cabeza, br };
  }
  const o3 = new THREE.Object3D(), col = new THREE.Color();
  function dibuja() {
    for (const [m, it] of lotes) {
      it.forEach((p, i) => { o3.position.set(p.x, p.y, p.z); o3.rotation.set(p.rx, p.ry, p.rz); o3.scale.setScalar(Math.max(p.s, .0001)); o3.updateMatrix(); m.setMatrixAt(i, o3.matrix); if (p.c) m.setColorAt(i, col.set(p.c)); });
      m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true;
    }
    s.background.setRGB(amb.r, amb.g, amb.b); s.fog.color.copy(s.background); s.fog.near = amb.cerca; s.fog.far = amb.lejos;
    sol.target.position.set(mira.x, 0, mira.z); sol.position.set(mira.x - 7, 17, mira.z + 11);
    cam.position.set(ojo.x, ojo.y, ojo.z); cam.lookAt(mira.x, mira.y, mira.z); cam.rotateZ(ojo.giro); r.render(s, cam);
  }
  const v = new THREE.Vector3(), aPantalla = (x, y, z) => { cam.updateMatrixWorld(); v.set(x, y, z).project(cam); return [(v.x + 1) * 540, (1 - v.y) * 960]; };
  return { s, cam, ojo, mira, amb, color, lote, bloque, bloqueRect, texto3d, persona, gente, mat, dibuja, aPantalla };
}

const marca = (linea, k) => { let on = false; return linea.trim().split(' ').map(w => { const ab = w.includes('*') && !on, n = (w.match(/\*/g) || []).length; if (ab) on = true; const h = `<${on ? 'b' : 'i'}>${w.replace(/\*/g, '')}</${on ? 'b' : 'i'}>`; if ((ab && n === 2) || (!ab && n === 1)) on = false; return h; }).join(' '); };
// ---- Texto en pantalla (dentro de la zona libre de Instagram, TikTok y Shorts: y 288–1248) ----
const capa = () => document.getElementById('dom');
export function titulo(tl, t0, t1, html, { y = 300, size = 92, color = C.tinta, ancho = 880, paso = .06 } = {}) {
  const d = document.createElement('div'); d.className = 'titulo'; d.style.cssText = `top:${y}px;font-size:${size}px;color:${color};width:${ancho}px;left:${540 - ancho / 2}px`;
  d.innerHTML = html.split('|').map(l => `<div>${marca(l)}</div>`).join(''); capa().append(d);
  const ps = d.querySelectorAll('i,b');
  if (t0 > 0) { gsap.set(d, { autoAlpha: 0 }); gsap.set(ps, { opacity: 0, filter: 'blur(14px)', scale: 1.18 }); } // en t0 = 0 ya está puesto: es la portada
  if (t0 > 0) tl.set(d, { autoAlpha: 1 }, t0).to(ps, { opacity: 1, filter: 'blur(0px)', scale: 1, duration: .3, stagger: paso, ease: 'expo.out' }, t0);
  tl.to(d, { opacity: 0, filter: 'blur(10px)', y: -26, duration: .16, ease: 'power2.in' }, t1 - .16).set(d, { autoAlpha: 0 }, t1); return d;
}
// grupos: ["texto", nº de palabras de la voz, claro?]; "*x*" = palabra clave
export function subtitulos(tl, grupos, colores) {
  let i = 0; const tot = grupos.reduce((a, g) => a + g[1], 0);
  if (tot !== palabras.length) throw new Error(`subtítulos: ${tot} palabras, la voz tiene ${palabras.length}`);
  grupos.forEach(([txt, n], k) => {
    const a = palabras[i], z = palabras[i + n - 1], sig = palabras[i + n]; i += n;
    if (!txt) return;
    const t0 = Math.max(.02, a.t - .04), t1 = Math.min(z.t + z.d + .35, sig ? sig.t - .04 : 1e9), [fondo, tinta, clave] = colores(a.t);
    const d = document.createElement('div'); d.className = 'sub'; d.innerHTML = `<div style="background:${fondo};color:${tinta};--k:${clave}">${marca(txt)}</div>`; capa().append(d);
    const caja = d.firstChild, ps = [...caja.children]; gsap.set(d, { autoAlpha: 0 }); gsap.set(ps, { opacity: .3 }); tl.set(d, { autoAlpha: 1 }, t0).fromTo(caja, { scale: .9 }, { scale: 1, duration: .18, ease: 'back.out(2)' }, t0);
    ps.forEach((p, j) => tl.to(p, { opacity: 1, duration: .1, ease: 'power3.out' }, t0 + (z.t - a.t) * .8 * j / Math.max(1, ps.length - 1)));
    tl.set(d, { autoAlpha: 0 }, t1);
  });
}
