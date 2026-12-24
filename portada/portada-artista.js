// Portada de LaFnn509: un vidrio empanado bajo la lluvia. Se limpia con el dedo y aparece el artista.
const url = n => new URL(n, import.meta.url).href
const css = document.createElement('style'); css.textContent = `
.vd{position:relative;height:100vh;height:100svh;overflow:hidden;background:#140008 url("${url('quieta-509.jpg')}") center/cover;color:#fff;font-family:Georgia,serif}
.vd canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:pan-y;cursor:crosshair}
.vd h1{position:absolute;margin:0;right:8px;top:50%;writing-mode:vertical-rl;transform:translateY(-50%);font:italic 400 clamp(36px,9svh,84px) Georgia,serif;letter-spacing:.06em;text-shadow:0 0 18px #ff2d5e;pointer-events:none}
.vd p{position:absolute;left:18px;top:14px;margin:0;font:italic 16px Georgia,serif;opacity:.85;pointer-events:none}
.vd a{position:absolute;width:86px;height:86px;display:grid;place-items:center;text-decoration:none;color:#fff;font:italic 17px Georgia,serif;border-radius:50% 50% 50% 50%/62% 62% 40% 40%;background:radial-gradient(circle at 32% 28%,#fff9 0 6%,#ff2d5e44 30%,#3a001866 100%);box-shadow:inset -6px -9px 16px #0006,0 10px 18px #0008}`
document.head.append(css)
const s = document.createElement('section'); s.className = 'vd'; s.setAttribute('aria-label', 'Portada de LaFnn509')
s.innerHTML = `<canvas></canvas><h1>LaFnn509</h1><p>limpia el vidrio con el dedo</p><a href="juego/index.html" style="left:18px;bottom:11svh">jugar</a><a href="https://32sosayon.com/orbe/" style="left:118px;bottom:4svh">orbe</a>`
document.body.prepend(s)
const c = s.querySelector('canvas'), x = c.getContext('2d'); let W = 0, H = 0, gotas = [], id = 0, vista = false
const niebla = a => { x.globalCompositeOperation = 'source-over'; x.fillStyle = `rgba(150,128,140,${a})`; x.fillRect(0, 0, W, H) }
const talla = () => { if (s.clientWidth === W && Math.abs(s.clientHeight - H) < 90) return; W = c.width = s.clientWidth; H = c.height = s.clientHeight; niebla(.93) }
const limpia = (px, py, r) => { x.globalCompositeOperation = 'destination-out'; const g = x.createRadialGradient(px, py, r * .25, px, py, r); g.addColorStop(0, '#000'); g.addColorStop(1, '#0000'); x.fillStyle = g; x.beginPath(); x.arc(px, py, r, 0, 7); x.fill(); x.globalCompositeOperation = 'source-over' }
let de = null
const punto = e => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] }
c.onpointerdown = e => { de = punto(e); limpia(...de, 42) }
c.onpointermove = e => { if (!de && e.pointerType !== 'mouse') return; const p = punto(e), a = de || p, n = Math.ceil(Math.hypot(p[0] - a[0], p[1] - a[1]) / 12) || 1; for (let i = 1; i <= n; i++) limpia(a[0] + (p[0] - a[0]) * i / n, a[1] + (p[1] - a[1]) * i / n, 42); de = p }
c.onpointerup = c.onpointercancel = c.onpointerleave = () => de = null
let t = 0
const cuadro = () => { id = requestAnimationFrame(cuadro); if (++t % 40 === 0) niebla(.035)
  if (gotas.length < 26 && Math.random() < .25) gotas.push({ x: Math.random() * W, y: Math.random() * H * .7, v: 0, r: 2 + Math.random() * 4 })
  for (const g of gotas) { if (Math.random() < .02) g.v = 1 + Math.random() * 5; g.v *= .985; g.y += g.v; if (g.v > .3) limpia(g.x, g.y, g.r * 1.1); x.fillStyle = '#fff5'; x.beginPath(); x.arc(g.x, g.y, g.v > .3 ? g.r * .7 : .7, 0, 7); x.fill() }
  gotas = gotas.filter(g => g.y < H && (g.v > .02 || Math.random() > .004)) }
talla(); addEventListener('resize', talla)
new IntersectionObserver(([e]) => { vista = e.isIntersecting; cancelAnimationFrame(id); if (vista) cuadro() }).observe(s)
