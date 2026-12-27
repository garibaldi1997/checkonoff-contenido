// Piezas comunes de los reels: iris de color, tarjeta de producto y cierre con GUÍA.
import { son } from './mundo.js';
const dom = () => document.getElementById('dom');
export function iris(tl, t, color, { x = 540, y = 900 } = {}) {
  const e = document.createElement('div'), o = { r: 0 }; dom().append(e); e.style.cssText = `position:absolute;inset:0;background:${color};clip-path:circle(0px at ${x}px ${y}px)`;
  tl.to(o, { r: 1450, duration: .42, ease: 'power3.in' }, t).set(o, { r: 0 }, t + .5); son(t + .05, 'fuera', .9);
  return () => { e.style.clipPath = `circle(${o.r}px at ${x}px ${y}px)`; }; // llamar en cada cuadro; el 3D cambia en t + .46
}
export function tarjeta(html, css = '') {
  const c = document.createElement('div'); c.className = 'tj'; dom().append(c);
  c.innerHTML = `<style>.tj,.tj *{font-family:Inter;letter-spacing:-.01em}.tj{position:absolute;left:120px;top:512px;width:840px;background:#fff;border-radius:44px;padding:38px 42px 34px;color:#0B1330;z-index:3;box-shadow:0 40px 80px rgba(6,40,24,.35)}.tj h3{font-size:44px;font-weight:800;margin-bottom:20px;display:flex;justify-content:space-between;align-items:baseline}.tj h3 span{font-size:32px;font-weight:600;color:#5a6684}.tj .f{display:flex;align-items:center;gap:14px;height:104px;border-top:2px solid #E7EBF3}.tj .n{font-size:36px;font-weight:700;width:170px}.tj .h{margin-left:auto;text-align:right;font-size:42px;font-weight:800;font-variant-numeric:tabular-nums}${css}</style>${html}`;
  return c;
}
export function cierre(tl, tCta, tGuia, saca) {
  const f = document.createElement('div'); f.id = 'fin'; f.innerHTML = `<style>#fin{position:absolute;inset:0;text-align:center;color:#fff;z-index:4;font-weight:900}#fin>div{position:absolute;left:120px;width:840px}#lg{top:330px}#lg img{width:270px}#es{top:610px;font-size:92px}#gu{top:738px;font-size:236px;line-height:1.05;color:#0B1330;letter-spacing:-.02em}#wa{top:1010px;font-size:60px;line-height:1.2}#wa span{font-size:78px}</style><div id="lg"><img src="lib/logo.png"></div><div id="es">Escríbenos</div><div id="gu">GUÍA</div><div id="wa">al WhatsApp<br><span>+52 440 180 2213</span></div>`;
  dom().append(f); gsap.set(f, { autoAlpha: 0 }); if (saca) tl.to(saca, { y: -1500, rotation: -4, duration: .36, ease: 'power3.in' }, tCta - .34); tl.set(f, { autoAlpha: 1 }, tCta - .06);
  gsap.set('#lg', { scale: 0, rotation: -25 }); gsap.set(['#es', '#wa'], { opacity: 0, y: 40 }); gsap.set('#gu', { scale: 0 });
  tl.to('#lg', { scale: 1, rotation: 0, duration: .55, ease: 'back.out(1.7)' }, tCta - .05).to('#es', { opacity: 1, y: 0, duration: .3, ease: 'expo.out' }, tCta + .05).to('#gu', { scale: 1, duration: .45, ease: 'back.out(1.9)' }, tGuia - .06).to('#wa', { opacity: 1, y: 0, duration: .35, ease: 'expo.out' }, tGuia + .3);
  son(tGuia - .05, 'golpe', .8); son(tGuia + .3, 'ding', 1);
}
// cambia la ropa de una persona(i)
export const viste = (p, hex) => { p.cuerpo.children[0].material.color.set(hex); p.br.forEach(b => b.children[0].material.color.set(hex)); };
// textura con dibujo propio: lienzo(ancho, alto, x => {...})
export function lienzo(THREE, w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export const contador = (tl, t0, t1, { y = 296, size = 180, color = '#fff' } = {}) => { const e = document.createElement('div'); e.className = 'titulo'; e.style.cssText = `top:${y}px;left:90px;width:900px;font-size:${size}px;color:${color}`; dom().append(e); gsap.set(e, { opacity: 0 }); tl.to(e, { opacity: 1, duration: .1 }, t0).to(e, { opacity: 0, filter: 'blur(10px)', duration: .16 }, t1 - .16); return e; };
