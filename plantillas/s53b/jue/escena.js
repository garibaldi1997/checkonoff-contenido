// "Cuarenta y ocho uvas" (31/12/2026): una mesa de Año Nuevo en una sola toma. Todo es función de t.
// Unidad: 1 = una uva (unos 2.8 cm). x derecha, y arriba, z hacia la cámara; la mesa está en y = 0.
import * as THREE from 'three';
import { RoundedBoxGeometry } from '../../motion/lib/RoundedBoxGeometry.js';
const T = window.TIEMPOS, N = window.MUESTRAS || 6, W = 1080, H = 1920;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), PI = Math.PI;
const az = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mez = (a, b, k) => a + (b - a) * k;
const suave = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
// ruido de valor 2D, para tela, madera y arrugas
const rv = (x, y) => { const h = (a, b) => az(a * 57.31 + b * 131.7), X = Math.floor(x), Y = Math.floor(y); let u = x - X, v = y - Y; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return mez(mez(h(X, Y), h(X + 1, Y), u), mez(h(X, Y + 1), h(X + 1, Y + 1), u), v); };
const fbm = (x, y) => rv(x, y) * .55 + rv(x * 2.1 + 9, y * 2.1) * .28 + rv(x * 4.3, y * 4.3 + 5) * .17;

// ---------- medidas ----------
const ASIENTOS = []; for (let f = 0; f < 5; f++) for (const l of [-1, 1]) ASIENTOS.push({ x: l * 13.5, z: 40 - 20 * f, l, f }); // el 0 es el plato protagonista
const VACIOS = [{ x: -9.6, z: -66, l: -1 }, { x: 9.6, z: -66, l: 1 }];
const VELAS = [V3(4.4, 11.4, 25.5), V3(0, 12.2, -10.8), V3(-9.9, 10.6, -53)];
const NOMBRES = ['Lupita', 'Beto', 'Chayo', 'Iván', 'Mary', 'Toño', 'Paty', 'Memo', 'Brenda', 'Chuy'];
const PA = 4, PB = 5, EX = 3.2, BORDE = 1.45;
// charola: distancia al borde del fondo y altura de la loza en ese punto
const sPlato = (dx, dz) => { const d = (Math.abs(dx / PA) ** EX + Math.abs(dz / PB) ** EX) ** (1 / EX); return (d - 1) * Math.hypot(dx, dz) / Math.max(d, .001); };
const perfil = s => s <= 0 ? .34 : s < BORDE ? .34 + .72 * (s / BORDE) ** 1.5 : s < BORDE + .35 ? 1.06 * (1 - (s - BORDE) / .35) : 0;

export default async function () {
  const r = new THREE.WebGLRenderer({ canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true });
  r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace;
  const s = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, W / H, 4, 420); s.background = new THREE.Color('#070302');

  // ---------- reflejos: un cuarto oscuro con velas y una ventana ----------
  { const e = new THREE.Scene(), add = (g, c, k, x, y, z) => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); };
    add(new THREE.SphereGeometry(40, 24, 16), '#2a1510', .35, 0, 0, .01); add(new THREE.PlaneGeometry(30, 14), '#ffb469', .8, 0, 28, 4);
    for (const [x, y, z, k] of [[9, 5, -8, 26], [-14, 6, -10, 18], [5, 4, 13, 14], [-9, 5, 12, 12]]) add(new THREE.PlaneGeometry(.9, 2.4), '#ff9a3c', k, x, y, z);
    add(new THREE.PlaneGeometry(5, 9), '#4a66a8', 1.6, -26, 10, 8);
    s.environment = new THREE.PMREMGenerator(r).fromScene(e, .02).texture; s.environmentIntensity = .5; }

  // ---------- luces ----------
  const luces = VELAS.map((p, i) => { const l = new THREE.PointLight('#ffb266', 1, 0, 2); l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.camera.near = .8; l.shadow.camera.far = 90; l.shadow.bias = -.004; l.shadow.normalBias = .06; l.shadow.radius = 2.2; s.add(l); return l; });
  const alta = new THREE.DirectionalLight('#ffc081', .55); alta.castShadow = true; alta.shadow.mapSize.set(2048, 2048); alta.shadow.bias = -.0012; alta.shadow.normalBias = .08; alta.shadow.radius = 3; s.add(alta, alta.target);
  s.add(new THREE.HemisphereLight('#ffb27a', '#2a0f16', .16)); const fondo = new THREE.PointLight('#ffab62', 620, 0, 2); fondo.position.set(6, 24, -66); s.add(fondo); // luz de otra vela, para ver las dos sillas vacías

  // ---------- texturas ----------
  const lienzo = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; };
  const tex = (c, srgb = true, rep) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
  const normales = (alt, w, h, k) => lienzo(w, h, g => { const im = g.createImageData(w, h), A = (x, y) => alt[((y + h) % h) * w + (x + w) % w]; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let nx = (A(x - 1, y) - A(x + 1, y)) * k, ny = (A(x, y + 1) - A(x, y - 1)) * k, q = 1 / Math.hypot(nx, ny, 1), i = (y * w + x) * 4; im.data[i] = (nx * q * .5 + .5) * 255; im.data[i + 1] = (-ny * q * .5 + .5) * 255; im.data[i + 2] = (q * .5 + .5) * 255; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); });
  // lino: trama de hilos irregulares
  const tela = (n, hilos) => { const a = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * hilos, v = y / n * hilos, iu = Math.floor(u), iv = Math.floor(v), g1 = .7 + .5 * az(iu + 900), g2 = .7 + .5 * az(iv + 300), A = Math.sin((u - iu) * PI) * g1, B = Math.sin((v - iv) * PI) * g2; a[y * n + x] = (iu + iv) % 2 ? A * .75 + B * .3 : B * .75 + A * .3; } return a; };
  const hTela = tela(1024, 128), nTela = tex(normales(hTela, 1024, 1024, 1.5), false, true);
  // damasco: rombos y hojas tono sobre tono
  const damasco = tex(lienzo(1024, 1024, (g, w) => {
    g.fillStyle = '#5e1020'; g.fillRect(0, 0, w, w); g.fillStyle = '#76182c';
    const flor = (x, y, k) => { g.save(); g.translate(x, y); for (let i = 0; i < 8; i++) { g.save(); g.rotate(i * PI / 4); const L = (i % 2 ? 105 : 170) * k; g.beginPath(); g.moveTo(0, -18 * k); g.bezierCurveTo(46 * k, -L * .4, 26 * k, -L * .8, 0, -L); g.bezierCurveTo(-26 * k, -L * .8, -46 * k, -L * .4, 0, -18 * k); g.fill(); g.restore(); } g.beginPath(); g.arc(0, 0, 15 * k, 0, 7); g.fill(); g.restore(); };
    for (const [x, y] of [[0, 0], [w, 0], [0, w], [w, w], [w / 2, w / 2]]) flor(x, y, 1);
    for (const [x, y] of [[w / 2, 0], [w / 2, w], [0, w / 2], [w, w / 2]]) flor(x, y, .5);
    const im = g.getImageData(0, 0, w, w); for (let i = 0; i < w * w; i++) { const k = .88 + .16 * hTela[i] + (az(i * .37) - .5) * .07; for (let c = 0; c < 3; c++) im.data[i * 4 + c] *= k; } g.putImageData(im, 0, 0);
  }), true, true);
  const madera = (c1, c2, tablas) => tex(lienzo(1024, 1024, (g, w) => { const im = g.createImageData(w, w), A = new THREE.Color(c1), B = new THREE.Color(c2); for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) { const tb = tablas ? Math.floor(x / w * tablas) : 0, bx = tablas ? (x / w * tablas) % 1 : .5, v = fbm(x / 26 + tb * 40, y / 240 + tb * 7), a = Math.sin((v * 9 + x / 60) * 3) * .5 + .5; let k = v * .6 + a * .3 + az(tb + 5) * .25; const j = bx < .012 || bx > .988 ? .25 : 1, i = (y * w + x) * 4; for (const [c, n] of [['r', 0], ['g', 1], ['b', 2]]) im.data[i + n] = 255 * Math.pow(mez(A[c], B[c], k), 1 / 2.2) * j; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); }), true, true);

  const malla = (g, m, x = 0, y = 0, z = 0, p = s) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const muchos = (g, m, L, p = s) => { const o = new THREE.InstancedMesh(g, m, L.length), q = new THREE.Object3D(); L.forEach((e, i) => { q.position.set(e.x || 0, e.y || 0, e.z || 0); q.rotation.set(e.rx || 0, e.ry || 0, e.rz || 0, 'YXZ'); q.scale.set(e.sx || e.s || 1, e.sy || e.s || 1, e.sz || e.s || 1); q.updateMatrix(); o.setMatrixAt(i, q.matrix); if (e.c) o.setColorAt(i, new THREE.Color(e.c)); }); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; p.add(o); return o; };

  // ---------- mantel: dobleces de plancha, arrugas y caída por los bordes ----------
  const MX = 21.8, MZ0 = -79, MZ1 = 51, tz = (MZ0 + MZ1) / 2, tzz = (MZ1 - MZ0) / 2;
  const altoMantel = (x, z) => { let h = (fbm(x * .16 + 30, z * .16 + 70) - .5) * .5 + (rv(x * .5, z * .22 + 11) - .5) * .13; for (const c of [-14.4, .4, 15]) h += .16 * Math.exp(-Math.abs(x - c - Math.sin(z * .1) * .15) * 3.2); for (const c of [30.6, 9.5, -11, -31, -55]) h += .15 * Math.exp(-Math.abs(z - c) * 3.2); return h; };
  { const nx = 190, nz = 420, vx = 13, g = new THREE.PlaneGeometry(1, 1, nx, nz), P = g.attributes.position, U = g.attributes.uv, R = 2.5;
    for (let i = 0; i < P.count; i++) { const X = (U.getX(i) * 2 - 1) * (MX + vx), Z = tz + (U.getY(i) * 2 - 1) * (tzz + vx);
      const qx = cl(X, -(MX - R), MX - R), qz = cl(Z - tz, -(tzz - R), tzz - R), dx = X - qx, dz = Z - tz - qz, d = Math.hypot(dx, dz), e = Math.max(0, d - R); let x = X, y = 0, z = Z;
      if (e > 0) { const nX = dx / d, nZ = dz / d, on = (Math.sin((X * Math.abs(nZ) + Z * Math.abs(nX)) * .55) + .5 * Math.sin((X * Math.abs(nZ) + Z * Math.abs(nX)) * .23 + 1)) * e * .085, a = R + 1 - Math.exp(-e) + on; x = qx + nX * a; z = tz + qz + nZ * a; y = -Math.max(0, e - .8 + .8 * Math.exp(-e * 1.3)); }
      P.setXYZ(i, x, y + altoMantel(X, Z) * suave(6, 0, e) - .14, z); U.setXY(i, X / 13, Z / 13); }
    g.computeVertexNormals(); const m = new THREE.MeshPhysicalMaterial({ map: damasco, normalMap: nTela, normalScale: new THREE.Vector2(.4, .4), roughness: .78, sheen: .7, sheenRoughness: .45, sheenColor: new THREE.Color('#7a2436'), side: 2, envMapIntensity: .5 }); malla(g, m).castShadow = false; malla(new THREE.BoxGeometry(MX * 2 - .6, 12, MZ1 - MZ0 - .6), new THREE.MeshBasicMaterial({ color: '#000' }), 0, -7.2, tz).receiveShadow = false; }
  // piso
  { const t = madera('#1b0d08', '#4a2816', 6); t.repeat.set(7, 7); const p = malla(new THREE.PlaneGeometry(460, 460), new THREE.MeshStandardMaterial({ map: t, roughness: .55, envMapIntensity: .35 }), 0, -27, -20); p.rotation.x = -PI / 2; p.castShadow = false; }

  // ---------- loza ----------
  const anillo = (perf, seg, col) => { const pos = [], idx = [], cs = [], n = perf.length; for (let j = 0; j < n; j++) for (let k = 0; k <= seg; k++) { const a = k / seg * PI * 2, c = Math.cos(a), q = Math.sin(a), e = 2 / EX, ux = Math.sign(c) * Math.abs(c) ** e, uz = Math.sign(q) * Math.abs(q) ** e, [f, ex, y, cc] = perf[j], l = Math.hypot(ux * PB, uz * PA) || 1; pos.push(ux * PA * f + ux * PB / l * ex, y, uz * PB * f + uz * PA / l * ex); const C = new THREE.Color(cc); cs.push(C.r, C.g, C.b); } for (let j = 0; j < n - 1; j++) for (let k = 0; k < seg; k++) { const a = j * (seg + 1) + k, b = a + seg + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cs, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; };
  const LZ = '#efe3cd', ORO = '#a8742a', pf = [[0, 0, .3, LZ], [.5, 0, .3, LZ], [.96, 0, .31, LZ]];
  for (let i = 0; i <= 16; i++) { const e = i / 16 * BORDE; pf.push([1, e, perfil(e + .0001), i >= 15 || (i >= 4 && i <= 4) ? ORO : LZ]); }
  pf.push([1, BORDE + .1, 1.0, ORO], [1, BORDE + .05, .9, LZ], [1, .5, .22, LZ], [1, -.3, .02, LZ], [.5, 0, .02, LZ]);
  const matLoza = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .28, clearcoat: .9, clearcoatRoughness: .12, side: 2, envMapIntensity: .8 });
  const gPlato = anillo(pf, 128); const platos = muchos(gPlato, matLoza, [...ASIENTOS.slice(1), ...VACIOS]); const plato0 = malla(gPlato, matLoza, ASIENTOS[0].x, 0, ASIENTOS[0].z);
  // sombra de contacto (oclusión) bajo cada cosa apoyada
  const mancha = tex(lienzo(128, 128, g => { const q = g.createRadialGradient(64, 64, 20, 64, 64, 64); q.addColorStop(0, 'rgba(0,0,0,.95)'); q.addColorStop(.55, 'rgba(0,0,0,.55)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }));
  const gM = new THREE.PlaneGeometry(1, 1); gM.rotateX(-PI / 2); const matM = new THREE.MeshBasicMaterial({ map: mancha, color: '#12020a', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const contacto = L => { const m = muchos(gM, matM, L); m.castShadow = m.receiveShadow = false; m.renderOrder = 1; return m; };
  contacto([...ASIENTOS, ...VACIOS].map(p => ({ x: p.x, y: .13, z: p.z, sx: 13.2, sz: 15.4 })).concat(VELAS.map(p => ({ x: p.x, y: .13, z: p.z, s: 6 }))));

  // ---------- cubiertos, copas ----------
  const CUB = ASIENTOS.filter((a, i) => i !== 0 && i !== 2); // ahí van el subtítulo y las tarjetas
  const plata = new THREE.MeshPhysicalMaterial({ color: '#d9c59a', metalness: 1, roughness: .24, envMapIntensity: 1.5 });
  const forma = f => { const q = new THREE.Shape(); f(q); const g = new THREE.ExtrudeGeometry(q, { depth: .07, bevelEnabled: true, bevelThickness: .06, bevelSize: .05, bevelSegments: 3, curveSegments: 10 }); g.rotateX(-PI / 2); g.computeVertexNormals(); return g; };
  const gCuch = forma(q => { q.moveTo(-.28, -5); q.quadraticCurveTo(0, -5.35, .28, -5); q.lineTo(.13, -.4); q.bezierCurveTo(.48, .4, .52, 3.4, .1, 4.8); q.quadraticCurveTo(-.2, 4.9, -.22, 4.2); q.lineTo(-.15, -.4); q.closePath(); });
  const gTen = forma(q => { q.moveTo(-.28, -5); q.quadraticCurveTo(0, -5.35, .28, -5); q.lineTo(.12, 1.2); q.bezierCurveTo(.2, 1.9, .62, 1.9, .62, 2.6); q.lineTo(.56, 4.6); for (const x of [.42, .1, -.22]) { q.lineTo(x, 4.6); q.lineTo(x - .02, 2.9); q.lineTo(x - .16, 2.9); q.lineTo(x - .18, 4.6); } q.lineTo(-.6, 4.6); q.lineTo(-.62, 2.6); q.bezierCurveTo(-.62, 1.9, -.2, 1.9, -.12, 1.2); q.closePath(); });
  muchos(gTen, plata, CUB.map((a, i) => ({ x: a.x, y: .16, z: a.z + 7.6 + az(i) * .3, ry: -a.l * -PI / 2 + (az(i + 5) - .5) * .12 }))); muchos(gCuch, plata, CUB.map((a, i) => ({ x: a.x, y: .16, z: a.z + 9.1 + az(i + 9) * .3, ry: a.l * PI / 2 + (az(i + 15) - .5) * .12 })));
  const torno = (p, n = 40) => new THREE.LatheGeometry(p.map(q => new THREE.Vector2(q[0], q[1])), n);
  const gCopa = torno([[0, .12], [1.7, .1], [1.75, .2], [.5, .36], [.18, .8], [.16, 4], [.3, 4.5], [1.15, 5.6], [1.5, 7], [1.42, 9], [1.3, 10.4]]), gSidra = torno([[0, 4.75], [.3, 4.8], [1.05, 5.7], [1.4, 7], [1.38, 7.8], [0, 7.8]]);
  const copas = ASIENTOS.slice(1).map((a, i) => ({ x: a.x + a.l * 3.4, z: a.z - 8.3 }));
  const vidrio = muchos(gCopa, new THREE.MeshPhysicalMaterial({ color: '#fff3dd', transparent: true, opacity: .16, roughness: .04, metalness: 0, clearcoat: 1, envMapIntensity: 3.2, side: 2, depthWrite: false }), copas); vidrio.castShadow = false; vidrio.renderOrder = 4;
  muchos(gSidra, new THREE.MeshPhysicalMaterial({ color: '#e2a02c', transparent: true, opacity: .6, roughness: .08, emissive: '#7a3f05', emissiveIntensity: .35, envMapIntensity: 1.3, depthWrite: false }), copas).renderOrder = 3;

  // ---------- velas ----------
  const laton = new THREE.MeshPhysicalMaterial({ color: '#b98532', metalness: 1, roughness: .3, envMapIntensity: 1.5 }), cera = [], llamas = [], halos = [];
  const gLlama = new THREE.PlaneGeometry(1.5, 3.4); gLlama.translate(0, 1.35, 0);
  const matLlama = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, k: { value: 1 }, f: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 u;uniform float t,k,f;void main(){vec2 p=vec2((u.x-.5)*2.,u.y);p.x+=sin(p.y*3.-t*7.+f)*.10*p.y*p.y;float y=p.y/max(k,.05);float yy=clamp(y,0.,1.),w=.62*sqrt(yy)*pow(1.-yy,.85);float d=1.-smoothstep(w*.25,w+.02,abs(p.x));d*=step(y,1.);vec3 c=mix(vec3(1.,.36,.07),vec3(1.,.8,.42),smoothstep(.0,.8,d));c=mix(vec3(.12,.2,.9)*.4,c,smoothstep(.02,.22,y));float h=1.-smoothstep(.0,.5,length(vec2(p.x*1.7,(y-.18)*2.2)));gl_FragColor=vec4(c*d*(3.6-1.9*h)*smoothstep(0.,.12,k),1.);}` });
  const halo = tex(lienzo(256, 256, g => { const q = g.createRadialGradient(128, 128, 0, 128, 128, 128); q.addColorStop(0, 'rgba(255,170,80,.5)'); q.addColorStop(.18, 'rgba(255,130,50,.2)'); q.addColorStop(.5, 'rgba(255,100,30,.05)'); q.addColorStop(1, 'rgba(255,90,20,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); }));
  VELAS.forEach((p, i) => { const h = p.y - 1.1, G = new THREE.Group(); G.position.set(p.x, 0, p.z); s.add(G);
    malla(torno([[0, .05], [2.3, .05], [2.45, .3], [2.2, .5], [.9, .7], [.5, 1.2], [.75, 1.8], [.4, 2.3], [.45, 2.8], [1.1, 3.3], [1.2, 3.5], [.62, 3.5], [.62, 3.2], [0, 3.2]], 48), laton, 0, 0, 0, G);
    const m = new THREE.MeshPhysicalMaterial({ color: '#f0ddbb', roughness: .5, sheen: .3, emissive: '#ff7a22', emissiveIntensity: 1 }); m.onBeforeCompile = q => { q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying float vA;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvA=position.y;'); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vA;').replace('#include <emissivemap_fragment>', `totalEmissiveRadiance*=.015+.42*exp(-(${h.toFixed(2)}-vA)*.75);`); };
    const L = []; for (let k = 0; k <= 20; k++) L.push([.56 + .02 * Math.sin(k * 1.7 + i), 3 + (h - 3) * k / 20]); L.push([.45, h + .06], [.25, h - .12], [0, h - .14]); malla(torno(L, 32), m, 0, 0, 0, G).castShadow = false; cera.push(m);
    for (let k = 0; k < 3; k++) malla(new THREE.CapsuleGeometry(.11, .8 + az(i * 7 + k) * 1.4, 4, 8), m, Math.cos(k * 2.3 + i) * .54, h - .7 - az(i * 5 + k) * .6, Math.sin(k * 2.3 + i) * .54, G).castShadow = false;
    malla(new THREE.CylinderGeometry(.05, .05, .6, 6), new THREE.MeshBasicMaterial({ color: '#140a06' }), 0, h + .1, 0, G).castShadow = false;
    const f = new THREE.Mesh(gLlama, matLlama()); f.position.set(p.x, h + .12, p.z); f.renderOrder = 6; f.material.uniforms.f.value = i * 2.1; s.add(f); llamas.push(f);
    const q = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); q.position.copy(p); q.scale.setScalar(26); q.renderOrder = 5; s.add(q); halos.push(q);
  });
  // ramas de olivo alrededor de los candeleros
  { const hj = new THREE.SphereGeometry(1, 10, 6); hj.scale(.32, .05, .95); const L = [], R = []; VELAS.forEach((p, v) => { for (let b = 0; b < 4; b++) { const a0 = b * PI / 2 + .5 + az(v * 9 + b) * .6; for (let k = 0; k < 9; k++) { const d = 2.3 + k * .36, a = a0 + k * .07, lado = k % 2 ? 1 : -1; L.push({ x: p.x + Math.sin(a) * d, y: .3 + az(k + b * 11 + v) * .35, z: p.z + Math.cos(a) * d, ry: a + lado * .75, rx: -.18 + az(k * 3 + b) * .3, rz: lado * .3, c: ['#5d7040', '#74834f', '#495a33'][Math.floor(az(k + b * 5 + v * 31) * 3)] }); } } }); muchos(hj, new THREE.MeshStandardMaterial({ roughness: .6, envMapIntensity: .6 }), L); }

  // ---------- sillas (en vez de muñecos): sacos y rebozos en las ocupadas ----------
  { const t = madera('#3a1c0d', '#7a4322', 0), m = new THREE.MeshStandardMaterial({ map: t, roughness: .42, envMapIntensity: .9 }), cojin = new THREE.MeshPhysicalMaterial({ color: '#b98a4a', roughness: .9, sheen: .6, normalMap: nTela });
    const partes = [[new RoundedBoxGeometry(15, 1.1, 14.5, 3, .4), m, 0, -10.6, 0], [new RoundedBoxGeometry(13.4, 1.6, 12.8, 5, .78), cojin, 0, -9.5, .2], [new RoundedBoxGeometry(14.6, 3.4, 1.1, 4, .5), m, 0, 10.4, 8.4], [new RoundedBoxGeometry(12.6, 1.5, .8, 3, .35), m, 0, 1, 7.6]];
    for (const x of [-6.7, 6.7]) partes.push([new THREE.CylinderGeometry(.62, .72, 38, 12), m, x, -8, 7.4, .045], [new THREE.CylinderGeometry(.6, .42, 16, 12), m, x, -19, -6.2, 0]); for (const x of [-3.4, 0, 3.4]) partes.push([new THREE.CylinderGeometry(.36, .36, 9, 8), m, x, 5.4, 8, .045]);
    const S = [...ASIENTOS.map((a, i) => ({ x: a.l * (28.8 + az(i + 3) * 2.2), z: a.z + (az(i + 8) - .5) * 1.6, ry: a.l * PI / 2 + (az(i + 60) - .5) * .22 })), { x: -10, z: -87.5, ry: PI + .14 }, { x: 10.4, z: -88.5, ry: PI - .2 }];
    for (const [g, mt, x, y, z, rx] of partes) { const G = g.clone(); if (rx) G.rotateX(rx); G.translate(x, y, z); muchos(G, mt, S); }
    const col = ['#26324d', '#6d5a3c', '#7b2f2a', '#3b4a3a', '#8b8070', '#2b2526', '#5a3a55'], tr = new THREE.PlaneGeometry(1, 1, 48, 40), P = tr.attributes.position;
    for (let i = 0; i < P.count; i++) { const u = P.getX(i), v = P.getY(i) + .5, d = (v - .5) * 27, a = Math.abs(d), on = Math.sin(u * 23) * .4 + Math.sin(u * 41 + 1) * .18; P.setXYZ(i, u * 15.6 * (1 - .012 * a), 12.6 - (a < 1 ? .5 * a * a : a - .5) + on * .1, 8.5 + Math.sign(d) * Math.min(a, 1) * 1.05 + on * cl(a / 9) * (d > 0 ? 1 : -1)); } tr.computeVertexNormals();
    muchos(tr, new THREE.MeshPhysicalMaterial({ roughness: .95, sheen: .5, side: 2, normalMap: nTela }), S.slice(0, 10).map((q, i) => ({ ...q, c: col[(i * 3) % 7] })).filter((q, i) => i % 5 !== 3)); }

  // ---------- tarjetas ----------
  const papel = (w, h, dib, k = 100) => { const c = lienzo(w * k, h * k, (g, a, b) => { g.fillStyle = '#f4ead6'; g.fillRect(0, 0, a, b); const im = g.getImageData(0, 0, a, b); for (let i = 0; i < a * b; i++) { const n = (az(i * .731) - .5) * 9 + (rv((i % a) / 5, Math.floor(i / a) / 5) - .5) * 9; for (let c = 0; c < 3; c++) im.data[i * 4 + c] += n; } g.putImageData(im, 0, 0); g.strokeStyle = '#a8742a'; g.lineWidth = k * .035; g.strokeRect(k * .22, k * .22, a - k * .44, b - k * .44); g.lineWidth = k * .014; g.strokeRect(k * .31, k * .31, a - k * .62, b - k * .62); g.textAlign = 'center'; g.fillStyle = '#4a0f1c'; dib(g, a / 2, k); }); const m = new THREE.MeshPhysicalMaterial({ map: tex(c), roughness: .82, envMapIntensity: .5 }), lado = new THREE.MeshStandardMaterial({ color: '#d9c8a6', roughness: .9 }); const g = new THREE.BoxGeometry(w, .09, h, 1, 1, 1); return malla(g, [lado, lado, m, lado, lado, lado]); };
  const txt = (g, t, x, y, px, it = true, c) => { if (c) g.fillStyle = c; g.font = `${it ? 'italic ' : ''}${px}px Caslon`; g.fillText(t, x, y); };
  const CZ = 30.2, CX = -13.5, mazo = [[40, 2030], [42, 2029], [44, 2028], [46, 2027], [48, 2026]].map(([h, a], i) => { const m = papel(9.2, 5.8, (g, x, k) => { txt(g, `${h} horas`, x, k * 2.5, k * 2.1); txt(g, 'a la semana', x, k * 3.72, k * .87, true, '#6e3f22'); g.textAlign = 'left'; const A = 'turno de día,', B = ' ' + a; g.font = `italic ${k * .87}px Caslon`; const wa = g.measureText(A).width; g.font = `${k * .87}px Caslon`; const wb = g.measureText(B).width; txt(g, A, x - (wa + wb) / 2, k * 4.98, k * .87, true, '#6e3f22'); txt(g, B, x - (wa + wb) / 2 + wa, k * 4.98, k * .87, false, '#8a5c1e'); }); m.position.set(CX + (az(i) - .5) * .25, .42 + i * .1, CZ + (az(i + 4) - .5) * .2); m.rotation.y = (az(i + 20) - .5) * .05; m.userData = { x: m.position.x, y: m.position.y, z: m.position.z, r: m.rotation.y }; return m; });
  const de80 = papel(11, 6.4, (g, x, k) => { txt(g, '10 personas × 8 horas', x, k * 1.4, k * .86, true, '#7a4a2a'); txt(g, '80 horas', x, k * 3.35, k * 2.1, true, '#4a0f1c'); txt(g, 'menos cada semana', x, k * 4.55, k * .92, true, '#7a4a2a'); txt(g, 'en 2030', x, k * 5.65, k * .92, true, '#7a4a2a'); }); de80.position.set(0, 1.75, 11.6); de80.rotation.x = .55;
  const fin = papel(15.4, 9, (g, x, k) => { txt(g, '2030 llega', x, k * 2.5, k * 1.95); txt(g, 'en tres años.', x, k * 4.95, k * 1.95); txt(g, 'Feliz año.', x, k * 7.55, k * 1.75, true, '#8a5c1e'); }, 90); fin.position.set(1.2, 2.95, -49.8); fin.rotation.set(.66, .0, 0);
  // atril de latón de las dos tarjetas inclinadas
  for (const [m, w] of [[de80, 11], [fin, 15.4]]) for (const k of [-.3, .3]) { const b = malla(new THREE.SphereGeometry(.42, 20, 14), laton, w * k, .22, (m === fin ? 4.5 : 3.2) + .05, m); }
  // nombres de los diez; en los dos lugares nuevos, un signo de interrogación
  const nombre = (t, x, z, ry, w = 5.6) => { const m = papel(w, 3.3, (g, c, k) => txt(g, t, c, k * (t === '?' ? 2.55 : 2.1), k * (t === '?' ? 2.7 : 1.35))); m.position.set(x, 1.42, z); m.rotation.set(1.0, ry, 0, 'YXZ'); return m; };
  ASIENTOS.slice(1).forEach((a, i) => nombre(NOMBRES[i + 1], a.x - a.l * (a.f === 4 ? -.6 : 2.6), a.z - 8.4, 0)); VACIOS.forEach(a => nombre('?', a.x, a.z - 8.1, 0, 4.4));

  // ---------- servilleta con el logo bordado ----------
  let servilleta, hoja; { const w = 13.4, h = 8.2, k = 90, hil = document.createElement('canvas'); hil.width = w * k; hil.height = h * k; const g = hil.getContext('2d'); // servilleta lisa: la marca va solo en la tarjeta, con el logo oficial
    const A = g.getImageData(0, 0, hil.width, hil.height).data, ww = hil.width, hh = hil.height, alt = new Float32Array(ww * hh);
    const cv = lienzo(ww, hh, c => { const im = c.createImageData(ww, hh); for (let y = 0; y < hh; y++) for (let x = 0; x < ww; x++) { const i = y * ww + x, a = A[i * 4 + 3] / 255, tr = Math.sin((x * .8 + y * .55) * 1.15), hz = Math.sin(x * PI / 5) * Math.sin(y * PI / 5), n = az(i * .37); alt[i] = a * (2.2 + tr * .8) + hz * .25; const b = [236, 224, 200], o = [104, 22, 36]; for (let q = 0; q < 3; q++) im.data[i * 4 + q] = mez(b[q] * (.95 + hz * .05), o[q] * (.95 + tr * .3), a) + (n - .5) * 10; im.data[i * 4 + 3] = 255; const bor = Math.min(x, y, ww - x, hh - y); if (Math.abs(bor - k * .42) < 2.5) for (let q = 0; q < 3; q++) im.data[i * 4 + q] *= .8; } c.putImageData(im, 0, 0); });
    const G = new THREE.PlaneGeometry(w, h, 60, 40); G.rotateX(-PI / 2); const P = G.attributes.position; const onda = (x, z) => .1 * Math.sin(x * .7 + z * .3) + .12 * rv(x * .5 + 7, z * .6) + .2 * Math.exp(-Math.abs(x) * 2.5) * .5;
    const lisa = new THREE.MeshPhysicalMaterial({ color: '#e4d6ba', roughness: .85, side: 2, normalMap: nTela, normalScale: new THREE.Vector2(.3, .3) }), bordada = new THREE.MeshPhysicalMaterial({ map: tex(cv), normalMap: tex(normales(alt, ww, hh, .9), false), roughness: .8, sheen: .4 });
    const pano = (g, dy, amp) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), b = Math.min(w / 2 - Math.abs(x), h / 2 - Math.abs(z)); p.setY(i, dy + .26 + onda(x, z) * amp - .2 * Math.exp(-b * 4)); } g.computeVertexNormals(); return g; };
    malla(pano(G.clone(), .12, .4), lisa, .3, 0, -37.15).rotation.y = -.03;
    // doblada como libro: el bordado queda escondido hasta el final
    servilleta = new THREE.Group(); servilleta.position.set(-.2, 0, -37.6); servilleta.rotation.y = .035; s.add(servilleta); hoja = new THREE.Group(); hoja.position.y = .5; servilleta.add(hoja);
    for (const l of [-1, 1]) { const q = new THREE.PlaneGeometry(w / 2, h, 30, 40), u = q.attributes.uv; q.rotateX(-PI / 2); q.translate(l * w / 4, 0, 0); for (let i = 0; i < u.count; i++) u.setX(i, u.getX(i) / 2 + (l > 0 ? .5 : 0)); pano(q, l > 0 ? -.3 : .42, 1.4); malla(q, bordada, 0, 0, 0, l > 0 ? hoja : servilleta); if (l > 0) { const b = q.clone(); b.translate(0, -.03, 0); malla(b, lisa, 0, 0, 0, hoja).castShadow = false; } }
    contacto([{ x: 0, y: .14, z: -37.4, sx: 17, sz: 11.5 }, { x: 0, y: .14, z: 13.8, sx: 14, sz: 5 }, { x: 1.2, y: .14, z: -47.2, sx: 20, sz: 7 }]); }

  // ---------- tarjeta con el logo OFICIAL (marca/logo-checkonoff.png), escondida en la servilleta ----------
  // Va sin iluminar y con el revelado de cámara deshecho por adelantado, para que salga en sus colores y no naranja.
  const tLogo = papel(9.2, 8.6, () => {}); { const im = await new THREE.ImageLoader().loadAsync('./logo-checkonoff.png'), k = 2, w = im.width * k, h = im.height * k, c = lienzo(w, h, g => { g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, w, h); g.globalCompositeOperation = 'destination-over'; g.fillStyle = '#fff'; g.beginPath(); g.arc(160 * k, 98 * k, 75 * k, 0, 7); g.fill(); g.fillRect(247 * k, 84 * k, 30 * k, 28 * k); /* blanco detrás de los huecos transparentes del archivo */ }), D = c.getContext('2d').getImageData(0, 0, w, h).data, F = new Float32Array(w * h * 4);
    const M1 = new THREE.Matrix3().set(.59719, .35458, .04823, .076, .90834, .01566, .0284, .13383, .83777).invert(), M2 = new THREE.Matrix3().set(1.60475, -.53108, -.07367, -.10208, 1.10813, -.00605, -.00327, -.07276, 1.07602).invert(), v = V3(), EXP = 3.12, luz = [.93, .915, .88];
    const contra = Array.from({ length: 1025 }, (_, i) => { let a = 0, b = 1; const o = i / 1024; for (let n = 0; n < 24; n++) { const m = (a + b) / 2; if (m + (m * m * (3 - 2 * m) - m) * .22 < o) a = m; else b = m; } return (a + b) / 2; });
    for (let i = 0; i < w * h; i++) { const o = [0, 1, 2].map(q => D[i * 4 + q] / 255 * luz[q]), l = o[0] * .3 + o[1] * .59 + o[2] * .11; v.fromArray(o.map(x => Math.pow(contra[Math.round(cl(l + (x - l) / 1.06) * 1024)], 2.2))).applyMatrix3(M2);
      v.fromArray(v.toArray().map(y => { y = cl(y, 0, .96); const a = 1 - .983729 * y, b = .0245786 - .432951 * y, d = -.000090537 - .238081 * y; return (-b + Math.sqrt(b * b - 4 * a * d)) / (2 * a); })).applyMatrix3(M1);
      const f = (h - 1 - Math.floor(i / w)) * w + i % w; F[f * 4] = Math.max(0, v.x) / EXP / .93; F[f * 4 + 1] = Math.max(0, v.y) / EXP; F[f * 4 + 2] = Math.max(0, v.z) / EXP / 1.16; F[f * 4 + 3] = D[i * 4 + 3] / 255; }
    const t = new THREE.DataTexture(F, w, h, THREE.RGBAFormat, THREE.FloatType); t.type = THREE.HalfFloatType; t.image.data = Uint16Array.from(F, x => THREE.DataUtils.toHalfFloat(Math.min(x, 60))); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true;
    const g = new THREE.PlaneGeometry(7.65, 7.65 * im.height / im.width); g.rotateX(-PI / 2); const m = malla(g, new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }), 0, .06, 0, tLogo); m.castShadow = m.receiveShadow = false; m.renderOrder = 8;
    for (const k of [-.3, .3]) malla(new THREE.SphereGeometry(.42, 20, 14), laton, 9.2 * k, .22, 4.35, tLogo); }
  function ponLogo(t) { const t0 = T.tarjetaFin + .62, e = suave(t0, t0 + .6, t), a = .942 * e; tLogo.visible = t > t0; tLogo.scale.setScalar(mez(.66, 1, e)); tLogo.rotation.set(a, .02 * (1 - e), 0); tLogo.position.set(mez(-3.5, .45, e), .75 + 4.3 * Math.sin(a), mez(-34.3, -31, e) - 4.3 * Math.cos(a) * mez(.66, 1, e)); }

  // PUNTO DE ENTRADA PARA UNA FOTO REAL: recorte PNG de una mano (con licencia y sin repetir) que toma las dos primeras uvas.
  // Poner aquí el archivo y listo: entra por la derecha en la primera campanada y sale con ellas.
  const FOTO_MANO = null; let mano = null;
  if (FOTO_MANO) { const t = await new THREE.TextureLoader().loadAsync(FOTO_MANO); t.colorSpace = THREE.SRGBColorSpace; mano = malla(new THREE.PlaneGeometry(14, 14 * t.image.height / t.image.width), new THREE.MeshStandardMaterial({ map: t, transparent: true, alphaTest: .05, roughness: .7 }), 0, 2.4, 40); mano.rotation.x = -PI / 2; }

  // ---------- uvas ----------
  const uK = VELAS.map(() => new THREE.Vector3()), uI = { value: [1, 1, 1] };
  const pielUva = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .3, clearcoat: .75, clearcoatRoughness: .16, specularIntensity: .7, envMapIntensity: .75 });
  pielUva.onBeforeCompile = q => { q.uniforms.uK = { value: uK }; q.uniforms.uI = uI;
    q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vO;uniform vec3 uK[3];uniform float uI[3];
float h3(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
float an=atan(vO.z,vO.x),cic=1.-smoothstep(.05,.085,length(vO.xz)+step(vO.y,0.)*9.),pun=1.-smoothstep(.02,.04,length(vO.xz)+step(0.,vO.y)*9.);
float ven=pow(abs(sin(an*5.+n3(vO*5.)*2.5)),14.)*.055*smoothstep(.05,.3,length(vO.xz));float flo=n3(vO*7.)*.6+n3(vO*19.)*.4;
diffuseColor.rgb=mix(diffuseColor.rgb*(.82+.3*n3(vO*3.3)),vec3(.62,.72,.42),ven);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.55,.6,.48),smoothstep(.45,.8,flo)*.16);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.12,.06,.02),max(cic,pun*.8));`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(.22,.6,smoothstep(.35,.8,flo));')
      .replace('#include <emissivemap_fragment>', `vec3 sV=normalize(vViewPosition),sP=-vViewPosition;vec3 sss=vec3(0.);for(int i=0;i<3;i++){vec3 L=uK[i]-sP;float d2=dot(L,L);L/=sqrt(d2);float at=min(uI[i]/d2,2.);float bk=pow(clamp(dot(sV,-normalize(L+normal*.45)),0.,1.),2.5);float wr=clamp((dot(normal,L)+.75)/1.75,0.,1.);sss+=at*(bk*.9+wr*.30);}
float orilla=pow(1.-clamp(dot(sV,normal),0.,1.),2.);totalEmissiveRadiance+=sss*vec3(1.,.62,.29)*mix(diffuseColor.rgb*1.15,vec3(.62,.8,.2)*.5,orilla*.5)*(1.-cic*.8);`); };
  // relleno para la orilla de la mesa y el piso; se apaga cuando la cámara sube
  const orilla = new THREE.PointLight('#ffb673', 0, 0, 2); orilla.position.set(-7, 13, 66); s.add(orilla);
  const nU = ASIENTOS.length * 48, gU = new THREE.SphereGeometry(.5, 24, 16); gU.scale(.95, 1.14, .95);
  const uvas = new THREE.InstancedMesh(gU, pielUva, nU); uvas.castShadow = uvas.receiveShadow = true; uvas.frustumCulled = false; s.add(uvas);
  const sombraU = new THREE.InstancedMesh(gM, matM, nU); sombraU.frustumCulled = false; sombraU.renderOrder = 2; s.add(sombraU);
  const tonos = ['#8fb03a', '#9dba45', '#84a534', '#a9bf52', '#94ad3f', '#b0bb55']; for (let i = 0; i < nU; i++) { const c = new THREE.Color(tonos[Math.floor(az(i + 700) * 6)]).multiplyScalar(.62 + az(i + 99) * .2); uvas.setColorAt(i, c); }
  const U = []; // columna 5 = las que se van: de abajo hacia arriba, en pares
  ASIENTOS.forEach((a, p) => { for (let c = 0; c < 6; c++) for (let f = 0; f < 8; f++) { const i = U.length, col = a.l < 0 ? c : 5 - c; U.push({ i, p, a, c, f, x0: a.x + (col - 2.5) * 1.06 + (az(i) - .5) * .07, z0: a.z + (f - 3.5) * 1.09 + (az(i + 50) - .5) * .07, x1: a.x - a.l * (7.05 + az(i + 21) * .35), z1: a.z + (f - 3.5) * 1.2 + (az(i + 31) - .5) * .25, par: Math.floor((7 - f) / 2), q0: new THREE.Quaternion().setFromEuler(new THREE.Euler(az(i + 1) * 6, az(i + 2) * 6, az(i + 3) * 6)) }); } });
  const SUELTAS = U.filter(u => u.c === 5); // 80
  const TODOS = [...ASIENTOS, ...VACIOS], alturaLoza = (x, z) => { for (const p of TODOS) if (Math.abs(x - p.x) < 6.5 && Math.abs(z - p.z) < 7.5) return perfil(sPlato(x - p.x, z - p.z)); return 0; };
  const rueda = (q, dx, dz) => { const d = Math.hypot(dx, dz); if (d < 1e-6) return; q.premultiply(new THREE.Quaternion().setFromAxisAngle(V3(dz / d, 0, -dx / d), d / .5)); };
  const caida = t => t < 0 ? 0 : t; const TR = 1.15; // cuánto tarda en salir una uva
  const sale = (u, t) => { const t0 = T.camp[u.par] + .1 + (u.f % 2 ? 0 : .1) + (u.p ? az(u.p * 5 + u.par) * .25 : 0), k = cl((t - t0) / TR), e = k < 1 ? 1 - Math.pow(1 - k, 2.6) : 1; return e; };
  // simulación previa (determinista): primero se juntan 10 filas de 8 al centro; luego 40 y 40 a los lugares vacíos
  const HZ = 120, SIM = [], tG = T.junta, tS = T.reparte, tF = T.dur + .2;
  { const E = SUELTAS.map(u => { const fila = (4 - u.a.f) * 2 + (u.a.l < 0 ? 0 : 1), k = u.f; // las que llegan primero ocupan el extremo opuesto
      const orden = u.a.f > 2 ? 7 - k : k; const gx = -u.a.l * (3.5 - orden) * 1.12, gz = (fila - 4.5) * -1.12 * -1; return { u, x: u.x1, z: u.z1, vx: 0, vz: 0, q: null, fila, lado: 0, gx, gz, w: 0, t0: tG + orden * .07 + az(u.i) * .05 }; });
    // reparto: mitad izquierda del cuadro a la izquierda; las filas del fondo salen primero y ocupan el fondo del plato
    const repartir = () => { for (const l of [-1, 1]) { const M = E.filter(e => Math.sign(e.gx) === l).sort((a, b) => a.gz - b.gz || Math.abs(b.gx) - Math.abs(a.gx)), D = VACIOS[l < 0 ? 0 : 1], TG = []; for (let f = 0; f < 8; f++) for (let c = 0; c < 5; c++) TG.push([D.x + (c - 2) * 1.09, D.z + (f - 3.5) * 1.12]); M.forEach((e, i) => { [e.hx, e.hz] = TG[i]; e.t1 = tS + Math.floor(i / 4) * .055 + az(i) * .03; e.lado = l; }); } }; repartir();
    const obst = [[VELAS[0].x, VELAS[0].z, 2.7], [VELAS[1].x, VELAS[1].z, 2.7], [VELAS[2].x, VELAS[2].z, 2.7]]; for (let x = -6; x <= 8; x += 1) obst.push([x, -46.6, .9]); for (let x = -5; x <= 5; x++) obst.push([x, 13.6, .9]);
    let foto = null; const n = Math.ceil((tF - tG) * HZ); let yaR = false; for (let k = 0; k <= n; k++) { const t = tG + k / HZ; if (!yaR && t >= tS - .03) { yaR = true; repartir(); }
      // si dos se estorban, cambian de lugar
      if (k % 3 === 0) for (let i = 0; i < E.length; i++) for (let j = i + 1; j < E.length; j++) { const a = E[i], b = E[j]; if (!a.ult || !b.ult || !a.f2 !== !b.f2 || (a.f2 && a.lado !== b.lado)) continue; const [p, q] = a.f2 ? ['hx', 'hz'] : ['gx', 'gz'], D = (u, v) => (u.x - v[p]) ** 2 + (u.z - v[q]) ** 2; if (D(a, b) + D(b, a) < D(a, a) + D(b, b) - .05) { [a[p], b[p]] = [b[p], a[p]]; [a[q], b[q]] = [b[q], a[q]]; } }
      for (const e of E) { const f2 = t >= e.t1; let W2; if (!f2) W2 = e.u.a.f === 2 ? [[e.gx, e.gz]] : [[e.u.a.l * 6.2, e.gz + Math.sign(e.u.a.z) * 1.5], [e.gx, e.gz]]; else { if (!e.f2) { e.f2 = 1; e.w = 0; } W2 = [[e.lado * (4.6 + Math.abs(e.gx) * .45), -28], [e.lado * (10.2 + Math.abs(e.gx) * .4), -49.5], [e.hx, e.hz]]; }
        const act = t >= e.t0, [mx, mz] = W2[Math.min(e.w, W2.length - 1)], ult = e.ult = e.w >= W2.length - 1; let dx = mx - e.x, dz = mz - e.z, d = Math.hypot(dx, dz); if (!ult && (d < 2.2 || (f2 ? e.z < mz : (e.z - mz) * Math.sign(e.u.a.z) < 0))) { e.w++; }
        let falta = d; for (let j = e.w; j < W2.length - 1; j++) falta += Math.hypot(W2[j + 1][0] - W2[j][0], W2[j + 1][1] - W2[j][1]);
        const vm = act ? Math.min(f2 ? 46 : 34, Math.sqrt(2 * (f2 ? 52 : 40) * falta), falta * 9) : 0, K = Math.min(1, (falta < 1.5 ? 16 : 5.5) / HZ); e.vx += ((d > .001 ? dx / d * vm : 0) - e.vx) * K; e.vz += ((d > .001 ? dz / d * vm : 0) - e.vz) * K; e.falta = falta; e.ax = e.x; e.az = e.z; e.x += e.vx / HZ; e.z += e.vz / HZ; }
      for (let it = 0; it < 3; it++) { for (let i = 0; i < E.length; i++) for (let j = i + 1; j < E.length; j++) { const a = E[i], b = E[j], dx = b.x - a.x, dz = b.z - a.z; if (Math.abs(dx) > 1 || Math.abs(dz) > 1) continue; const d = Math.hypot(dx, dz) || .01; if (d < 1) { const o = (1 - d) / d * .5; let wa = 1, wb = 1; if (a.falta < .12 && b.falta > 1) { wa = .3; wb = 1.7; } else if (b.falta < .12 && a.falta > 1) { wa = 1.7; wb = .3; } a.x -= dx * o * wa; a.z -= dz * o * wa; b.x += dx * o * wb; b.z += dz * o * wb; } }
        for (const e of E) for (const [ox, oz, or] of obst) { const dx = e.x - ox, dz = e.z - oz, d = Math.hypot(dx, dz), m = or + .5; if (d < m && d > .001) { e.x = ox + dx / d * m; e.z = oz + dz / d * m; } } }
      foto = E.map((e, i) => { const q = k ? foto[i].q.clone() : giroFinal(e.u); rueda(q, e.x - e.ax, e.z - e.az); if (k) { const M = Math.hypot(e.x - e.ax, e.z - e.az) * HZ; if (M < 60) { e.vx = mez(e.vx, (e.x - e.ax) * HZ, .5); e.vz = mez(e.vz, (e.z - e.az) * HZ, .5); } } return { x: e.x, z: e.z, y: 0, q }; }); SIM.push(foto); }
    E.forEach((e, i) => { e.u.k = i; }); window.META = E; window.PRUEBA = { fin: Math.max(...E.map(e => Math.hypot(e.x - e.hx, e.z - e.hz))), junto: Math.max(...E.map((e, i) => { const f = SIM[Math.floor((tS - tG) * HZ) - 1][i]; return Math.hypot(f.x - e.gx, f.z - e.gz); })) }; }
  function giroFinal(u) { const q = u.q0.clone(); rueda(q, u.x1 - u.x0, u.z1 - u.z0); return q; }
  const o3 = new THREE.Object3D(), Q = new THREE.Quaternion();
  function ponUvas(t) {
    const ta = t - T.desde, llega = Math.exp(-ta * 5.2), dzP = 1.5 * llega; plato0.position.z = ASIENTOS[0].z + dzP; // el plato termina de llegar a la mesa
    for (const u of U) { let x = u.x0, z = u.z0, y; Q.copy(u.q0);
      if (u.p === 0) { const res = 1.5 * llega + .16 * Math.exp(-ta * 4.5) * Math.sin(ta * 24 + u.i) * (ta > 0 ? 1 : 0); z += res; rueda(Q, 0, res - dzP); }
      // una uva se adelanta: tiembla, se asoma al borde y se regresa
      if (u.p === 0 && u.c === 5 && u.f === 7 && ta < 2.3) { const a = suave(.78, 1.22, ta) * (1 - suave(1.5, 1.95, ta)), e = 2.15 * a + .07 * Math.sin(ta * 46) * suave(.5, .7, ta) * (1 - suave(.85, 1., ta)) + .13 * Math.sin((ta - 1.2) * 17) * suave(1.15, 1.25, ta) * (1 - suave(1.45, 1.6, ta)); x += e; rueda(Q, e, 0); }
      if (u.c === 5 && t >= tG) { const f = (t - tG) * HZ, a = Math.min(SIM.length - 2, Math.floor(f)), k = cl(f - a), A = SIM[a][u.k], B = SIM[a + 1][u.k]; x = mez(A.x, B.x, k); z = mez(A.z, B.z, k); Q.slerpQuaternions(A.q, B.q, k); }
      else if (u.c === 5) { const e = sale(u, t); if (e > 0) { const dx = (u.x1 - u.x0) * e, dz = (u.z1 - u.z0) * e; x = u.x0 + dx; z = u.z0 + dz; rueda(Q, dx, dz); } }
      // cada campanada hace temblar la loza
      let br = 0; for (const c of T.camp) { const d = t - c; if (d > 0 && d < .7) br += Math.abs(Math.sin(d * 38 + u.i * 1.7)) * .06 * Math.exp(-d * 8); }
      // la cuenta: cada uva da un brinquito cuando le toca (6 columnas de 8 = 6 días de 8 horas)
      if (u.p === 0) { const d = t - T.cuenta[0] - (u.c * 8 + u.f) / 47 * (T.cuenta[1] - T.cuenta[0]); if (d > 0 && d < .3) br += .85 * Math.sin(PI * d / .3); }
      y = alturaLoza(x, z - (u.p === 0 && t < 3 ? dzP : 0)) + .5 + br; const enMesa = y < .56 + br; if (enMesa && x > -10 && x < 1.2 && z > 25.5 && z < 33.5 && t > tG) y += .75 * suave(0, .8, Math.min(x + 10, 1.2 - x, z - 25.5, 33.5 - z)); if (enMesa) y += altoMantel(x, z) - .14 + .1;
      o3.position.set(x, y, z); o3.quaternion.copy(Q); o3.scale.setScalar(.95 + az(u.i + 400) * .09); o3.updateMatrix(); uvas.setMatrixAt(u.i, o3.matrix);
      o3.position.set(x, y - .47, z); o3.quaternion.identity(); o3.scale.setScalar(1.5); o3.updateMatrix(); sombraU.setMatrixAt(u.i, o3.matrix); }
    uvas.instanceMatrix.needsUpdate = sombraU.instanceMatrix.needsUpdate = true;
  }
  const levanta = (m, t0, t, a) => { const k = cl((t - t0) / .55), e = 1 - Math.pow(1 - k, 3), reb = k < 1 ? 0 : Math.exp(-(t - t0 - .55) * 9) * Math.sin((t - t0 - .55) * 26) * .05, g = mez(-PI, a, e) + reb, h = m.userData.h; m.rotation.x = g; m.position.y = .3 + h / 2 * Math.abs(Math.sin(g)); m.position.z = m.userData.z + h / 2 * (1 - Math.cos(g)) * .5 + h * .5 * Math.sin(PI * e) * 0; };
  de80.userData = { h: 6.4, z: 11.6 }; fin.userData = { h: 9, z: -49.8 };
  function ponTarjetas(t) { levanta(de80, T.tarjeta80, t, .55); levanta(fin, T.tarjetaFin, t, .66); hoja.rotation.z = PI * (1 - suave(T.tarjetaFin + .3, T.tarjetaFin + .95, t)); hoja.position.y = .72 + .35 * (hoja.rotation.z / PI); [4, 3, 2, 1].forEach((i, n) => { const m = mazo[i], d = m.userData, k = cl((t - T.camp[n] - .04) / .5), e = 1 - Math.pow(1 - k, 3); m.position.set(d.x + e * (9.5 + n * .25), d.y + Math.sin(PI * Math.min(1, e * 1.02)) * 1.1 * (e < 1 ? 1 : 0) + e * (.3 - d.y + .2 + n * .1), d.z - e * (1.2 - n * .8)); m.rotation.set(0, d.r - e * (.18 + (az(n + 3) - .3) * .5), Math.sin(PI * e) * .22); }); }

  // ---------- humo de la vela que se apaga ----------
  const humoT = tex(lienzo(64, 64, g => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,.5)'); q.addColorStop(.5, 'rgba(255,255,255,.16)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }));
  const humo = Array.from({ length: 60 }, () => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: humoT, transparent: true, depthWrite: false, color: '#c9b3a0', opacity: 0 })); m.renderOrder = 7; m.visible = false; s.add(m); return m; });
  function ponHumo(t) { humo.forEach((m, i) => { const n = T.apaga + .06 + i * .045, e = t - n; m.visible = e > 0 && e < 2.6; if (!m.visible) return; const y = e * 5.2, w = Math.sin(y * .55 - t * 1.7 + 1) * .16 * y * .5 + Math.sin(y * 1.1 + n * 3) * .06 * y; m.position.set(VELAS[2].x + w, VELAS[2].y - .7 + y, VELAS[2].z); m.scale.setScalar(.34 + e * .75); m.material.opacity = .2 * suave(0, .15, e) * (1 - e / 2.6) * (1 - i / 75); }); }

  // ---------- cámara: una sola curva, sin cortes ----------
  const pt = T.cam, comp = pt[0].slice(1).map((_, c) => { const x = pt.map(p => p[0]), y = pt.map(p => p[c + 1]), n = x.length, d = [], m = []; for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i])); m[0] = d[0]; m[n - 1] = 0; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]); return t => { t = cl(t, x[0], x[n - 1]); let i = 0; while (i < n - 2 && t > x[i + 1]) i++; const h = x[i + 1] - x[i], k = (t - x[i]) / h, k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * y[i] + (k3 - 2 * k2 + k) * h * m[i] + (3 * k2 - 2 * k3) * y[i + 1] + (k3 - k2) * h * m[i + 1]; }; });
  // [t, mira x, y, z, distancia, elevación°, giro°, apertura]
  const camara = t => { const [x, y, z, d, el, gi, ap] = comp.map(f => f(t)), e = el * PI / 180, g = gi * PI / 180, mano = [Math.sin(t * .9) * .0011, Math.sin(t * .63 + 2) * .0011].map(v => v * d); return { m: V3(x, y, z), o: V3(x + d * Math.cos(e) * Math.sin(g) + mano[0], y + d * Math.sin(e) + mano[1], z + d * Math.cos(e) * Math.cos(g)), ap, d }; };

  // ---------- acumulación: suaviza bordes, sombras, foco y movimiento ----------
  const rt = (w, h, z) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: z, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  const A = rt(W, H, true), S = rt(W, H, false), B1 = rt(W / 4, H / 4, false), B2 = rt(W / 4, H / 4, false), B3 = rt(W / 12, H / 12, false), B4 = rt(W / 12, H / 12, false);
  const cq = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), sq = new THREE.Scene(), qm = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); qm.frustumCulled = false; sq.add(qm); const VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const paso = (fs, un, o = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;' + fs, uniforms: un, depthTest: false, depthWrite: false, ...o });
  const mSuma = paso('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(a,u).rgb,vec3(14.))*k,1.);}', { a: { value: A.texture }, k: { value: 1 / N } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, transparent: true });
  const mBri = paso('uniform sampler2D a;uniform vec2 p;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++)for(int j=0;j<4;j++)c+=texture2D(a,u+(vec2(float(i),float(j))-1.5)*p).rgb;c/=16.;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.7,1.8,l),1.);}', { a: { value: S.texture }, p: { value: new THREE.Vector2(1 / W, 1 / H) } });
  const mBor = paso('uniform sampler2D a;uniform vec2 p;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-7;i<=7;i++){float w=exp(-float(i*i)/22.);c+=texture2D(a,u+p*float(i)).rgb*w;s+=w;}gl_FragColor=vec4(c/s,1.);}', { a: { value: null }, p: { value: new THREE.Vector2() } });
  const mFin = paso(`uniform sampler2D a,b,c;uniform float ex,f,neg;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec3 aces(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*v,0.,1.);}
void main(){vec3 v=texture2D(a,u).rgb+texture2D(b,u).rgb*.22+texture2D(c,u).rgb*.3;vec2 q=(u-vec2(.5,.52))*vec2(.9,1.);v*=1.-.62*smoothstep(.22,.78,length(q));v=aces(v*ex*vec3(.93,1.,1.16));v=pow(v,vec3(1./2.2));v=mix(v,v*v*(3.-2.*v),.22);float l=dot(v,vec3(.3,.59,.11));v=mix(vec3(l),v,1.06);v+=(h(u*vec2(1080.,1920.)+f*17.3)-.5)*.022*(1.-l*.6);gl_FragColor=vec4(v,1.);}`, { a: { value: S.texture }, b: { value: B1.texture }, c: { value: B3.texture }, ex: { value: 1 }, f: { value: 0 }, neg: { value: 0 } });
  const pinta = (m, d) => { qm.material = m; r.setRenderTarget(d); r.render(sq, cq); };
  r.autoClear = true;
  const flama = (t, i) => 1 + .055 * Math.sin(t * 9.1 + i * 2) + .04 * Math.sin(t * 15.7 + i * 5) + .05 * Math.sin(t * 3.3 + i), I0 = [330, 330, 330], subEl = document.getElementById('sub');
  const inv = new THREE.Matrix4(), dA = V3(), dB = V3();
  function render(t) { t += T.desde;
    r.setRenderTarget(S); r.setClearColor(0, 1); r.clear();
    for (let k = 0; k < N; k++) {
      const tk = t + (k + .5) / N * .5 / 30, a = k * 2.399963, ra = Math.sqrt((k + .5) / N), lx = Math.cos(a) * ra, ly = Math.sin(a) * ra, ks = k - k % 2, as = ks * 2.399963, rs = Math.sqrt((ks + 1) / N), lz = Math.cos(as) * rs, lw = Math.sin(as) * rs; // la sombra se recalcula una de cada dos pasadas
      ponUvas(tk); ponTarjetas(tk); ponLogo(tk); ponHumo(tk);
      const c = camara(tk), ap = suave(T.apaga + .3, T.apaga, tk) * (1 - .35 * suave(T.apaga - .25, T.apaga - .05, tk));
      cam.position.copy(c.o); cam.lookAt(c.m); cam.updateMatrixWorld(); dA.setFromMatrixColumn(cam.matrixWorld, 0); dB.setFromMatrixColumn(cam.matrixWorld, 1); cam.position.addScaledVector(dA, lx * c.ap).addScaledVector(dB, ly * c.ap);
      const fp = 960 / Math.tan(17 * PI / 180) / c.d; cam.setViewOffset(W, H, (k + .5) / N - .5 - lx * c.ap * fp, ((k * .618034) % 1) - .5 + ly * c.ap * fp, W, H); cam.updateMatrixWorld(); inv.copy(cam.matrixWorld).invert();
      VELAS.forEach((p, i) => { const f = flama(tk, i) * (i === 2 ? ap : 1); luces[i].position.set(p.x + lz * .45 + Math.sin(tk * 4 + i) * .12, p.y + .5 + ((ks * .7549) % 1 - .5) * .7, p.z + lw * .45); luces[i].intensity = I0[i] * f; uK[i].copy(luces[i].position).applyMatrix4(inv); uI.value[i] = I0[i] * f; cera[i].emissiveIntensity = f * 1.0; llamas[i].quaternion.setFromEuler(new THREE.Euler(0, Math.atan2(c.o.x - p.x, c.o.z - p.z), 0)); llamas[i].material.uniforms.t.value = tk; llamas[i].material.uniforms.k.value = (i === 2 ? ap : 1) * (.93 + .1 * (f - 1) * 8); llamas[i].visible = i < 2 || ap > .02; halos[i].material.opacity = f * .8; });
      const an = Math.max(46, c.d * .42); alta.target.position.set(c.m.x, 0, c.m.z); alta.position.set(c.m.x + 18 + lz * 9, 90, c.m.z - 26 + lw * 9); Object.assign(alta.shadow.camera, { left: -an, right: an, top: an, bottom: -an, near: 20, far: 170 }); alta.shadow.camera.updateProjectionMatrix(); orilla.intensity = 620 * (1 - suave(T.frases[8][0], T.frases[8][0] + 2.2, tk)); alta.intensity = mez(.42, 1.0, suave(60, 150, c.d));
      r.shadowMap.needsUpdate = k === ks; r.setRenderTarget(A); r.autoClear = true; r.render(s, cam); r.autoClear = false; pinta(mSuma, S); r.autoClear = true;
    }
    pinta(mBri, B2); const bl = (o, d, x, y) => { mBor.uniforms.a.value = o.texture; mBor.uniforms.p.value.set(x, y); pinta(mBor, d); };
    bl(B2, B1, 4 / W, 0); bl(B1, B2, 0, 4 / H); bl(B2, B4, 12 / W, 0); bl(B4, B3, 0, 12 / H); bl(B2, B1, 4 / W, 0);
    mFin.uniforms.f.value = Math.round(t * 30) % 97; mFin.uniforms.ex.value = mez(3.5, 2.75, suave(62, 120, camara(t).d)); pinta(mFin, null);
    const g = T.sub.find(g => t >= g[0] && t < g[1]); subEl.textContent = g ? g[2] : ''; subEl.parentNode.style.setProperty('--v', g ? cl((t - g[0]) / .12 + (g[0] <= 0 ? 1 : 0)) * cl((g[1] - t) / .12) : 0); if (g) subEl.style.opacity = cl((t - g[0]) / .12 + (g[0] <= 0 ? 1 : 0)) * cl((g[1] - t) / .12);
    r.getContext().finish();
  }
  window.X = { r, s, cam, luces, alta, THREE };
  return { render, info: { prueba: window.PRUEBA } };
}
