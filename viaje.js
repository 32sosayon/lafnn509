// Viajar a la otra pagina por agua: arrastra la lancha hasta la otra orilla
{
const s = document.createElement('section'); s.setAttribute('aria-label', 'Viajar a la página de 27gunssosa')
s.style.cssText = 'position:relative;height:62svh;overflow:hidden;touch-action:none;background:linear-gradient(#1a0610,#4a1230 45%,#0d2742 45%,#05101f);color:#fff;font-family:Georgia,serif;user-select:none;-webkit-user-select:none'
s.innerHTML = `<p style="position:absolute;top:14px;left:0;right:0;text-align:center;margin:0">cruza el agua en la lancha</p><div style="position:absolute;right:4%;top:36%;font:italic 24px Georgia,serif">27gunssosa</div><svg viewBox="0 0 100 100" role="button" tabindex="0" aria-label="Cruzar a la página de 27gunssosa" style="position:absolute;width:112px;height:112px;cursor:grab;left:8%;top:52%;filter:drop-shadow(0 10px 8px #0008)"><path fill="#8d0f24" d="M4 58h92L78 82H18z"/><path fill="#f3e9ec" d="M26 58V40h30l12 18z"/><path stroke="#ddd" stroke-width="3" d="M40 40V14"/><path fill="#ff2d5e" d="M40 14l22 8-22 8z"/></svg>`
document.body.append(s)
const v = s.querySelector('svg'); let de = null, x = 0, y = 0, fue = false
const parte = () => { if (fue) return; fue = true; v.animate([{ transform: `translate(${x}px,${y}px)` }, { transform: `translate(${innerWidth}px,${y - 40}px) scale(.45)` }], { duration: 1100, easing: 'ease-in', fill: 'forwards' }).onfinish = () => location.href = 'https://27gunssosa.pages.dev/' }
v.onpointerdown = e => { de = [e.clientX - x, e.clientY - y]; v.setPointerCapture(e.pointerId) }
v.onpointermove = e => { if (!de || fue) return; x = e.clientX - de[0]; y = Math.max(-20, Math.min(20, e.clientY - de[1])); v.style.transform = `translate(${x}px,${y}px)`; if (x > s.clientWidth * .5) { de = null; parte() } }
v.onpointerup = v.onpointercancel = () => { if (!de) return; de = null; x = y = 0; v.style.transform = '' }
v.onkeydown = e => { if (e.key === 'Enter') parte() }
addEventListener('pageshow', () => { fue = false; x = y = 0; v.style.transform = ''; v.getAnimations().forEach(a => a.cancel()) })
}
