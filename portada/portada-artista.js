// Portada de LaFnn509: un fanzine de papel. Cada tema es una entrada que se arrastra y se abre en YouTube.
const temas = [['DiFFSb80etE', 'Bajo la lluvia'], ['6rE374t4N7A', 'Una 23'], ['iKqxeh79DGM', 'Como esa vez'], ['UJWhZvGrWWs', 'Pensándote'], ['O-vhmHMKsgY', 'Diablo Ma'], ['JWoAlVIVl_g', 'Glock']]
const css = document.createElement('style'); css.textContent = `
.fz{min-height:100svh;background:#efe6d2;color:#141210;font-family:'Arial Narrow',Impact,sans-serif;padding:18px 16px 32px;overflow:hidden;position:relative}
.fz h1{margin:0;font:900 clamp(56px,22vw,170px)/.82 Impact,'Arial Black',sans-serif;text-transform:uppercase;letter-spacing:-.02em}
.fz h1 b{display:block;color:#efe6d2;background:#e8340c;padding:4px 8px;transform:rotate(-2deg);width:max-content}
.fz nav{display:flex;gap:10px;margin:22px 0;flex-wrap:wrap}
.fz nav a{color:#141210;text-decoration:none;font:900 26px Impact,sans-serif;text-transform:uppercase;border:3px solid #141210;padding:8px 22px;box-shadow:5px 5px 0 #141210;background:#ffd400}
.fz nav a+a{background:#fff}
.fz ul{list-style:none;margin:0;padding:0;display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
.fz li a{display:block;background:#fff;padding:8px 8px 4px;color:#141210;text-decoration:none;box-shadow:0 6px 14px #0003;font:italic 700 17px Georgia,serif;transform:rotate(var(--r))}
.fz li img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;filter:grayscale(1) contrast(1.25);background:#141210}
.fz li a:hover img,.fz li a:focus-visible img{filter:none}
.fz li span{display:block;padding:6px 2px}`
document.head.append(css)
const s = document.createElement('section'); s.className = 'fz'; s.setAttribute('aria-label', 'Portada de LaFnn509')
s.innerHTML = `<h1>LaFnn<b>509</b></h1><nav><a href="juego/index.html">Jugar</a><a href="https://32sosayon.com/orbe/">Orbe</a></nav><ul>${temas.map(([id, n], i) => `<li><a href="https://www.youtube.com/watch?v=${id}" target="_blank" rel="noopener" style="--r:${[-3, 2, -1, 3, -2, 1][i]}deg"><img src="https://i.ytimg.com/vi/${id}/hqdefault.jpg" alt="" loading="lazy" referrerpolicy="no-referrer"><span>${n}</span></a></li>`).join('')}</ul>`
document.body.prepend(s)
window.listaPortada = true
