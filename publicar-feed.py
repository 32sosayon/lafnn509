from datetime import datetime
import html,json,re,sys
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

NS={'a':'http://www.w3.org/2005/Atom','y':'http://www.youtube.com/xml/schemas/2015'}
def publicaciones(payload,canal):
    if len(payload)>240000 or b'<!DOCTYPE' in payload.upper():raise ValueError('Respuesta inválida')
    feed=ET.fromstring(payload)
    if feed.findtext('y:channelId',namespaces=NS) not in (canal,canal.removeprefix('UC')):raise ValueError('Canal no coincide')
    rows={}
    for item in feed.findall('a:entry',NS):
        if item.findtext('y:channelId',namespaces=NS)!=canal:continue
        vid=item.findtext('y:videoId','',NS)
        name=item.findtext('a:title','',NS).strip()
        pub=item.findtext('a:published','',NS)
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}',vid) or not name:continue
        try: date=datetime.fromisoformat(pub.replace('Z','+00:00'))
        except ValueError:continue
        if date.tzinfo is None:continue
        rows.setdefault(vid,(date,vid,name[:200]))
    if not rows:raise ValueError('Sin publicaciones verificables')
    return [(vid,name) for _,vid,name in sorted(rows.values(),reverse=True)[:9]]


from urllib.parse import urlsplit
import tempfile

def bajar(url,limit):
    from urllib.error import URLError
    from time import sleep
    for n in range(2):
        try:
            with urlopen(url,timeout=15) as r: b=r.read(limit+1)
            if len(b)>limit:raise ValueError('Respuesta demasiado grande')
            return b
        except (URLError,TimeoutError,OSError):
            if n:raise
            sleep(2)
def arte_de_canal(a):
    f=Path('/tmp')/f'videos-{a["handle"]}.html'
    s=f.read_text();m=re.search(r'var ytInitialData\s*=\s*',s)
    j=json.JSONDecoder().raw_decode(s[m.end():])[0]
    h=j['header']['pageHeaderRenderer']['content']['pageHeaderViewModel']
    av=h['image']['decoratedAvatarViewModel']['avatar']['avatarViewModel']['image']['sources']
    bn=h['banner']['imageBannerViewModel']['image']['sources']
    def safe(url):
        u=urlsplit(url)
        if u.scheme!='https' or u.netloc!='yt3.googleusercontent.com' or not re.fullmatch(r'/[A-Za-z0-9_=,.-]+',u.path):
            raise ValueError('Arte de canal no válido')
        return url
    return safe(av[-1]['url']),safe(min(bn,key=lambda x:abs(x['width']-1138))['url'])

def destacados(a):
    def leer(tab):
        try:
            h=Path(f'/tmp/yt-web-{a["handle"]}-{tab}.html').read_text()
            if f'https://www.youtube.com/channel/{a["channel"]}' not in h:return {}
            m=re.search(r'var ytInitialData\s*=\s*',h)
            j=json.JSONDecoder().raw_decode(h[m.end():])[0]
            return next(x['tabRenderer'].get('content',{}) for x in j['contents']['twoColumnBrowseResultsRenderer']['tabs'] if x.get('tabRenderer',{}).get('selected'))
        except (OSError,KeyError,StopIteration,ValueError,AttributeError):return {}
    def buscar(x,key):
        if isinstance(x,dict):
            for k,v in x.items():
                if k==key:yield v
                else:yield from buscar(v,key)
        if isinstance(x,list):
            for v in x:yield from buscar(v,key)
    shorts=[]; posts=[]
    for v in buscar(leer('shorts'),'shortsLockupViewModel'):
        vid=v.get('onTap',{}).get('innertubeCommand',{}).get('reelWatchEndpoint',{}).get('videoId','')
        t=v.get('overlayMetadata',{}).get('primaryText',{}).get('content','Short').strip()
        if re.fullmatch(r'[A-Za-z0-9_-]{11}',vid):
            sources=v.get('thumbnailViewModel',{}).get('thumbnailViewModel',{}).get('image',{}).get('sources',[])
            image=next((q.get('url','') for q in sources if urlsplit(q.get('url','')).netloc=='i.ytimg.com' and urlsplit(q.get('url','')).scheme=='https' and f'/vi/{vid}/' in q.get('url','') and q.get('height',0)>q.get('width',0)),f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg')
            shorts.append((vid,t or 'Short',image))
    for v in buscar(leer('posts'),'backstagePostRenderer'):
        pid=v.get('postId','')
        author=v.get('authorEndpoint',{}).get('browseEndpoint',{}).get('browseId','')
        words=''.join(x.get('text','') for x in v.get('contentText',{}).get('runs',[])).split()
        if re.fullmatch(r'Ug[A-Za-z0-9_-]{12,80}',pid) and author in ('',a['channel']):
            time=v.get('publishedTimeText',{})
            date=time.get('simpleText') or ''.join(x.get('text','') for x in time.get('runs',[]))
            posts.append((pid,' '.join(words[:20])+('…' if len(words)>20 else '') if words else 'Publicación de la comunidad',date[:42]))
    return shorts[:6],posts[:4]

STYLE='''
*{box-sizing:border-box} :root{color-scheme:dark} body{margin:0;background:#0c0b10;color:#f7f3ed;font:16px system-ui,sans-serif}
.hero{position:relative;isolation:isolate;overflow:hidden;border-bottom:1px solid #ffffff29}
.hero::before{content:'';position:absolute;inset:0;z-index:-2;background:var(--cover) center 38%/cover;filter:blur(8px) saturate(1.25);transform:scale(1.035);opacity:.52}
.hero::after{content:'';position:absolute;inset:0;z-index:-1;background:radial-gradient(ellipse at 15% 28%,var(--glow),transparent 63%),linear-gradient(0deg,#0c0b10,#0c0b1025)}
.wrap{width:min(1120px,calc(100% - 2rem));margin:auto}header{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1.2rem 0;border-bottom:1px solid #ffffff40}
header strong{display:flex;align-items:center;gap:.65rem;letter-spacing:.04em}header img{width:40px;height:40px;border-radius:12px;object-fit:cover;border:1px solid #ffffff55}.mast{width:100%;height:clamp(77px,14vw,155px);display:block;object-fit:cover;border-radius:0 0 18px 18px;border-bottom:1px solid #ffffff40}.player-area{min-width:0}.liner{display:flex;gap:.7rem;align-items:center}.liner .portrait{width:55px;height:55px;object-fit:cover;border-radius:50%;border:1px solid var(--accent)} a{color:inherit} button,a{touch-action:manipulation} a:focus-visible,button:focus-visible{outline:3px solid var(--accent);outline-offset:4px}
.stage{display:grid;grid-template-columns:minmax(0, .67fr) minmax(0,1.75fr);gap:clamp(1.2rem,4vw,3.8rem);align-items:center;padding:clamp(1.15rem,3vw,2.6rem) 0}
.eyebrow{text-transform:uppercase;font-size:.73rem;letter-spacing:.18em;color:var(--accent);font-weight:750}
h1{font-size:clamp(2.7rem,6vw,5.7rem);line-height:.92;letter-spacing:-.065em;overflow-wrap:anywhere;margin:.32em 0}.context{color:#e6deec;max-width:34ch;line-height:1.5}
.screen{display:block;width:100%;min-height:200px;aspect-ratio:16/9;border:1px solid #ffffff30;border-radius:14px;background:#17131e;overflow:hidden}
iframe{display:block;width:100%;height:100%;min-height:200px;border:0}.controls{display:flex;align-items:center;gap:.7rem;flex-wrap:wrap;margin-top:.75rem}
button.cta{border:0;border-radius:99px;padding:.75rem 1rem;font:inherit;font-weight:750;color:#18151c;background:var(--accent);cursor:pointer}
main.wrap{padding:2rem 0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(215px,100%),1fr));gap:1rem}
.clip{display:block;color:inherit;background:#211d28;border:1px solid #ffffff18;border-radius:12px;overflow:hidden;text-decoration:none}
.clip[aria-current=true]{border-color:var(--accent)}.clip img{width:100%;height:auto;display:block;aspect-ratio:16/9;object-fit:cover}.clip span{display:block;padding:.8rem}
.audio-panel{margin-top:2.5rem;padding:1rem 1.25rem;border:1px solid #ffffff26;border-radius:18px;background:linear-gradient(120deg,#472d2329,#0b0d15);}.audio-panel h2{margin:.27rem 0}.audio-panel p{color:#e0d8e5}.audio-panel a{display:inline-block;margin:.7rem .7rem 0 0;font-size:.85rem}.audio-panel .soundcloud-player{width:100%;height:435px;min-height:330px;margin-top:.95rem;border-radius:12px}.coleccionable{margin-top:2.5rem;padding:1.2rem;border:1px solid #ffffff25;border-radius:18px;background:#181829}.visor3d{min-height:0}.visor3d model-viewer{margin-top:1rem;width:100%;height:min(54vh,420px);min-height:240px;background:radial-gradient(ellipse,#323042,#11101a);border-radius:12px}.download3d{margin-left:.7rem;display:inline-block}.social{margin-top:2.45rem}.social h2{margin-bottom:.3rem}.social>p{margin-top:0;color:#d3cddd}.shortgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(140px,100%),1fr));gap:.85rem;max-width:1020px}.shortcard{position:relative;display:block;background:#19151f;border:1px solid #ffffff24;border-radius:14px;overflow:hidden;text-decoration:none;aspect-ratio:9/16}.shortcard img{width:100%;height:100%;object-fit:cover;display:block}.shortcard .caption{position:absolute;inset:auto 0 0;background:linear-gradient(transparent,#0c0818f5);padding:2.25rem .75rem .7rem;font-weight:650;overflow-wrap:anywhere}.shortcard .tag{position:absolute;top:.5rem;left:.55rem;background:#140f22e8;padding:.25rem .44rem;border-radius:.4rem;border:1px solid #ffffff5c;color:var(--accent);font-size:.72rem}.posts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:.8rem;list-style:none;padding:0}.posts a{display:block;height:100%;background:#211d28;border:1px solid #ffffff26;padding:1rem 1rem 1.1rem;border-radius:14px;text-decoration:none}.posts a:hover,.shortcard:hover{border-color:var(--accent)}.posts small{display:block;color:var(--accent);margin-bottom:.55rem}.posts strong{display:block;line-height:1.45}.posts span{display:block;margin-top:.75rem;color:#ded6ea;font-size:.86rem}footer{border-top:1px solid #ffffff25;margin-top:2.5rem;padding:1.4rem 0;color:#e6deec}
@media(max-width:720px){.stage{grid-template-columns:1fr;gap:1rem}.player-area{grid-row:1}.mast{height:72px}.stage{padding-top:.85rem}.context{max-width:none}h1{font-size:clamp(2.25rem,11vw,4.2rem)}}'''
JS='''
(() => {
  const frame=document.querySelector('#player'), screen=document.querySelector('.screen'), title=document.querySelector('h1');
  const label=document.querySelector('#now-kind'), state=document.querySelector('#player-status'), sound=document.querySelector('#play-sound'), out=document.querySelector('#watch');
  const start=screen.dataset.video, clips=[...document.querySelectorAll('[data-clip]')];
  const notice=document.querySelector('#projection-note'), share=document.querySelector('#share-clip'), shareState=document.querySelector('#share-status');
  const flat=new Set((screen.dataset.flat||'').split(','));
  const idOk=/^[A-Za-z0-9_-]{11}$/;
  let soundWidget=null;
  let player=null, ready=false, requested=false, initial=null, muted=true, current=start;
  function mark(id,name){
    if(!idOk.test(id))return;
    current=id; title.textContent=name; label.textContent=id===start?'Última publicación del canal':'Ahora en pantalla';
    document.body.style.setProperty('--cover', 'url("https://i.ytimg.com/vi/'+id+'/hqdefault.jpg")');
    out.href='https://www.youtube.com/watch?v='+id;
    frame.title=name;
    notice.hidden=!flat.has(id);
    clips.forEach(a=>{if(a.dataset.clip===id)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});
  }
  function play(id,name,withSound){
    soundWidget?.pause();
    mark(id,name);requested=true;muted=!withSound;
    if(ready){if(muted)player.mute();else player.unMute();if(id===initial)player.playVideo();else player.loadVideoById(id);initial=id;}
    else if(withSound){frame.src='https://www.youtube.com/embed/'+id+'?autoplay=1&playsinline=1&enablejsapi=1&origin='+encodeURIComponent(location.origin);initial=id;}
    state.textContent=muted?'Inicio en silencio':'Reproduciendo con sonido';
    sound.textContent=muted?'Reproducir con sonido':'Activar sonido';
  }
  sound.addEventListener('click',()=>play(current,title.textContent,true));
  clips.forEach(a=>a.addEventListener('click',e=>{
    if(e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();play(a.dataset.clip,a.dataset.title,true);
    screen.scrollIntoView({block:'nearest'});
  }));
  share.hidden=false;
  share.addEventListener('click', async()=>{
    const dest=new URL(location.href);
    dest.hash=new URLSearchParams({v:current}).toString();
    try{
      if(navigator.share){await navigator.share({title:title.textContent,url:dest.href});return;}
      if(navigator.clipboard){await navigator.clipboard.writeText(dest.href);shareState.textContent='Enlace copiado.';return;}
      throw Error('No hay portapapeles.');
    }catch(e){if(e?.name!=='AbortError')shareState.textContent='Copia este enlace: '+dest.href;}
  });
  const preselect=clips.find(a=>a.dataset.clip===new URLSearchParams(location.hash.slice(1)).get('v'));
  if(preselect&&preselect.dataset.clip!==start){
    mark(preselect.dataset.clip,preselect.dataset.title);
    frame.src='https://www.youtube.com/embed/'+current+'?playsinline=1&enablejsapi=1&origin='+encodeURIComponent(location.origin);
  }else mark(start,title.textContent);
  const verModelo=document.querySelector('#ver-coleccionable');
  if(verModelo)verModelo.addEventListener('click',async()=>{
    const feedback=document.querySelector('#estado-coleccionable');
    verModelo.disabled=true;feedback.textContent='Cargando el visor…';
    try{
      await import('https://cdn.jsdelivr.net/npm/@google/model-viewer@4.0.0/dist/model-viewer.min.js');
      const v=document.createElement('model-viewer');
      for(const [k,val] of Object.entries({src:'./Coleccionable-32.glb',alt:'Medalla virtual original de esta portada','camera-controls':'','camera-orbit':'18deg 73deg auto','touch-action':'pan-y','interaction-prompt':'none',reveal:'auto'}))v.setAttribute(k,val);
      v.addEventListener('load',()=>feedback.textContent='Arrastra para girar la pieza.',{once:true});
      v.addEventListener('error',()=>feedback.textContent='El visor no pudo abrir la pieza. Puedes descargar el GLB.',{once:true});
      document.querySelector('.visor3d').replaceChildren(v);
    }catch{feedback.textContent='El visor no cargó. El archivo sigue disponible para descargar.';verModelo.disabled=false;}
  });
  const listen=document.querySelector('#listen-soundcloud');
  if(listen)listen.addEventListener('click',()=>{
    if(ready)player.pauseVideo();
    requested=true;
    const audio=document.createElement('iframe');
    audio.title='Catálogo de 27gunssosa en SoundCloud';
    audio.src=listen.dataset.player;
    audio.allow='autoplay';
    audio.className='soundcloud-player';
    document.querySelector('#soundcloud-player').replaceChildren(audio);
    const widgetScript=document.createElement('script');
    widgetScript.src='https://w.soundcloud.com/player/api.js';
    widgetScript.onload=()=>{
      soundWidget=SC.Widget(audio);
      soundWidget.bind(SC.Widget.Events.PLAY,()=>{if(ready)player.pauseVideo();});
    };
    document.head.append(widgetScript);
    listen.hidden=true;
  },{once:true});
  let vis=false;
  function auto(){if(ready&&vis&&!requested&&!document.hidden&&!matchMedia('(prefers-reduced-motion: reduce)').matches&&!navigator.connection?.saveData)play(current,title.textContent,false);}
  function visibilidad(){
    const r=screen.getBoundingClientRect();
    const w=Math.max(0,Math.min(r.right,innerWidth)-Math.max(r.left,0));
    const h=Math.max(0,Math.min(r.bottom,innerHeight)-Math.max(r.top,0));
    vis=r.width>0&&r.height>0&&w*h>r.width*r.height*.5;
    auto();
  }
  if('IntersectionObserver' in window){const observer=new IntersectionObserver(visibilidad,{threshold:[0,.5,.55,1]});observer.observe(screen);}
  window.addEventListener('pageshow',visibilidad);
  window.addEventListener('resize',visibilidad,{passive:true});
  document.addEventListener('visibilitychange',visibilidad);
  document.addEventListener('visibilitychange',auto);
  window.onYouTubeIframeAPIReady=()=>{
    player=new YT.Player('player',{events:{
      onReady(){ready=true;initial=initial||current;visibilidad();},
      onAutoplayBlocked(){state.textContent='Tu navegador pide un toque para reproducir.';},
      onError(){state.textContent='Este video no se puede reproducir aquí. Ábrelo en YouTube.';},
      onStateChange(e){if(e.data===YT.PlayerState.PLAYING){soundWidget?.pause();state.textContent=player.isMuted()?'Reproduciendo en silencio':'Reproduciendo con sonido';}}
    }});
  };
  const s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';document.head.append(s);
})();'''
def pagina(a,rows):
 e=html.escape;k=a['handle'];n=e(a['name']);vid,title=rows[0];avatar,banner=a['arte'];glow={'27gunssosa':'#a4a82955','lafnn509':'#8028758a','32sosayon':'#1579699a'}[k];channel='https://www.youtube.com/channel/'+a['channel']
 bio={'27gunssosa':'Videoclips y visualizers de 27gunssosa. Junto a LaFnn509 publicó Run Run.',
      'lafnn509':'Videoclips y letras de LaFnn509. Junto a 27gunssosa publicó Run Run.',
      '32sosayon':'Publicaciones del canal 32sosayon. Explora también su web y proyectos.'}[k]
 source=('<a href="https://music.amazon.com/artists/B0H6MJ4659/lafnn509">Run Run en Amazon Music ↗</a>' if k!='32sosayon' else '<a href="https://32sosayon.com/">Web de 32sosayon ↗</a>')
 sc=('<section class="audio-panel" id="musica"><span class="eyebrow">Música</span><h2>SoundCloud de 27gunssosa</h2><p>Escucha su catálogo aquí, en el reproductor original.</p><button class="cta" id="listen-soundcloud" type="button" data-player="https://w.soundcloud.com/player/?url=https%3A%2F%2Fapi.soundcloud.com%2Fusers%2F1402377144&amp;visual=true&amp;show_artwork=true&amp;auto_play=false">Abrir reproductor</button><div id="soundcloud-player"></div><a href="https://soundcloud.com/27gunssosa">Perfil de SoundCloud ↗</a></section>' if k=='27gunssosa' else '')
 cards=''.join(f'<a class="clip" data-clip="{v}" data-title="{e(t,quote=True)}" href="https://www.youtube.com/watch?v={v}"'+(' aria-current="true"' if v==vid else '')+f'><img src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="" width="480" height="270" loading="lazy"><span>{e(t)}</span></a>' for v,t in rows)
 sho,pos=destacados(a)
 shorts_cards=''.join(f'<a class="shortcard" href="https://www.youtube.com/shorts/{v}"><img src="{e(img)}" alt="" width="405" height="720" loading="lazy"><span class="tag">Short ↗</span><span class="caption">{e(t)}</span></a>' for v,t,img in sho)
 posts_items=''.join(f'<li><a href="https://www.youtube.com/post/{v}"><small>{e(d or n)}</small><strong>{e(t)}</strong><span>Abrir publicación ↗</span></a></li>' for v,t,d in pos)
 social=(f'<section class="social" id="shorts"><h2>Shorts</h2><p>Clips en formato vertical del canal.</p><div class="shortgrid">{shorts_cards}</div></section>' if sho else '')+(f'<section class="social" id="comunidad"><h2>Comunidad</h2><p>Publicaciones del artista en YouTube.</p><ul class="posts">{posts_items}</ul><a href="{channel}/posts">Ver todas en YouTube ↗</a></section>' if pos else '')
 origin='https://32sosayon.github.io' 
 flat='vy2ImfZEMOE,E2B678ZLDks' if k=='32sosayon' else ''
 hidden='' if flat and vid in flat.split(',') else 'hidden'
 return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="strict-origin-when-cross-origin"><title>{n} | Estrenos</title><style>{STYLE}</style></head>
<body style="--accent:{a['color']};--glow:{glow};--cover:url('https://i.ytimg.com/vi/{vid}/hqdefault.jpg')"><div class="hero"><div class="wrap"><header><strong><img src="{e(avatar)}" width="40" height="40" alt="">{n}</strong><a href="{channel}">Canal de YouTube ↗</a></header><img class="mast" src="{e(banner)}" alt="Arte del canal de {n}"><section class="stage"><div><div class="liner"><img class="portrait" src="{e(avatar)}" alt="" width="55" height="55"><span id="now-kind" class="eyebrow">Última publicación del canal</span></div><h1>{e(title)}</h1><p class="context">{e(bio)}</p></div><div class="player-area"><div class="screen" data-video="{vid}" data-flat="{flat}"><iframe id="player" src="https://www.youtube.com/embed/{vid}?enablejsapi=1&amp;playsinline=1&amp;origin={origin}" title="{e(title)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div><div class="controls"><button class="cta" id="play-sound" type="button">Reproducir con sonido</button><a id="watch" href="https://www.youtube.com/watch?v={vid}">Abrir en YouTube ↗</a><button class="cta" type="button" id="share-clip" hidden>Compartir video</button></div><small id="share-status" role="status"></small><p id="projection-note" {hidden}>YouTube entrega este video en plano. La versión publicada no permite girar la cámara.</p><p id="player-status" role="status"></p></div></section></div></div>
<main class="wrap"><h2>Del canal</h2><div class="grid">{cards}</div>{social}{sc}<section class="coleccionable" id="coleccionable"><span class="eyebrow">Pieza descargable</span><h2>Medalla 3D · {n}</h2><p>Diseño original de esta portada, no un retrato ni un modelo oficial del artista.</p><button class="cta" type="button" id="ver-coleccionable">Girar en 3D</button><a class="download3d" href="./Coleccionable-32.glb" download>Descargar GLB</a><p role="status" id="estado-coleccionable"></p><div class="visor3d"></div></section><footer>{source}</footer></main><script>{JS}</script></body></html>'''

# Respaldo aprobado del último despliegue correcto (23-12-2026 UTC).
# Se comprueban los bytes originales antes de indicar que el catálogo está guardado.
import base64,hashlib,zlib
from urllib.error import HTTPError

_SNAPSHOT = {
    'index.html': ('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'),
    'canal.json': ('71bc06350f5e1dec22a6a15d10c4b1e5ba6b2432057cd172e235f9f6706c40f2', 'eNptkV1vgkAQRf/KZNMHm0iiolX75idaVPqhEDVNM+Iqq8uuZYGITf97EexDSR8ne8/J3pkv4nooBOXkEcii91Klx8XMrRldDJPD2dZaZmPVIWUgMdtSqdLUek0egoHerIf1WTN7muBQiEalDRosBEJNJ+9lWBNmfp6p12z3jWkh1ZO+BKoQbHqBkn01wyQJmHufk4snx1vFRuA4qkA+U6FQbGVIoWTtdsxlyHMUMs1NYGmx54+mptovC4I+ww2XMMU8+OTIDrfHNv/YF4IGl+4xD/FXtTzrfuIbg/+KJBIwZDCnsMXNzVvtcnOcbE8r/a/3DLXmPhJKybR9ykfXMhBGkMBS5qij6fOddaor41hAO4EUPbzzUnCEe/SlSptYYYAQ00sO99lw+LZpVWhY/GoXDxI4woRHMcPfrfNsdenWUpooTwZhduLrdJLqNnz/AL4Aoxs='),
}
def recuperar_catalogo(a):
    if a['handle']!='lafnn509' or a['channel']!='UCQ1ekUNc2GBatyjxV-8K5ZA':raise ValueError('Respaldo corresponde a otro artista')
    datos={}
    for n,(digest,contenido) in _SNAPSHOT.items():
        b=zlib.decompress(base64.b64decode(contenido,validate=True))
        if hashlib.sha256(b).hexdigest()!=digest:raise ValueError('Respaldo inválido: '+n)
        datos[n]=b
    catalogo=json.loads(datos['canal.json'])
    if catalogo['channel']!=a['channel'] or not catalogo.get('videos') or a['channel'].encode() not in datos['index.html']:raise ValueError('Canal guardado incorrecto')
    marca=b'<main class="wrap">'
    if datos['index.html'].count(marca)!=1:raise ValueError('Portada guardada inválida')
    datos['index.html']=datos['index.html'].replace(marca,marca+'<p role="status">Catálogo guardado: actualizado el 23/12/2026. No pudimos consultar nuevos estrenos ahora.</p>'.encode('utf-8'),1)
    return datos

def catalogo_en_linea(a):
    handle=a['handle'];channel=a['channel']
    for tab in ('shorts','posts'):
        b=bajar(f'https://www.youtube.com/@{handle}/{tab}',4_000_000)
        doc=b.decode('utf-8')
        if f'https://www.youtube.com/channel/{channel}' not in doc or 'var ytInitialData' not in doc:raise ValueError('No se pudo comprobar la pestaña '+tab)
        Path(f'/tmp/yt-web-{handle}-{tab}.html').write_text(doc)
    rows=publicaciones(bajar('https://www.youtube.com/feeds/videos.xml?'+urlencode({'channel_id':channel}),240000),channel)
    expected=a['minimo']
    actual=list(map(len,destacados(a)))
    if any(n>0 and m==0 for n,m in zip(expected,actual)):raise ValueError('Falta verificar una sección que antes tenía contenido')
    shorts,posts=destacados(a)
    return {'index.html':pagina(a,rows).encode('utf-8'),'canal.json':json.dumps({'channel':channel,'videos':rows,'shorts':shorts,'posts':posts},ensure_ascii=False).encode('utf-8')}

def preparar_catalogo(a):
    try:return catalogo_en_linea(a),'catálogo verificado en línea'
    except HTTPError as error:
        if error.code not in (502,503,504):raise
        return recuperar_catalogo(a),'catálogo guardado; YouTube HTTP '+str(error.code)

def acceso_juego(datos):
    if not Path('juego/index.html').is_file():return datos
    marca=b'<main class="wrap">'
    if datos['index.html'].count(marca)!=1:raise ValueError('Entrada de portada inválida')
    lite='<a href="./juego/compatible.html">Jugar en modo compatible (PS4 / navegador antiguo)</a>' if Path('juego/compatible.html').is_file() else ''
    nav=('<nav aria-label="Juego"><p><a class="cta" href="./juego/">Jugar LaFnn509</a> '+lite+'</p></nav>').encode('utf-8')
    datos['index.html']=datos['index.html'].replace(marca,marca+nav,1)
    return datos

if __name__=='__main__':
    a=json.loads(Path('artista.json').read_text())
    handle=a['handle'];channel=a['channel']
    if not re.fullmatch(r'[A-Za-z0-9_]{2,64}',handle) or not re.fullmatch(r'UC[A-Za-z0-9_-]{22}',channel):raise ValueError('Configuración incorrecta')
    datos,estado=preparar_catalogo(a)
    datos=acceso_juego(datos)
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for nombre,b in datos.items():(out/nombre).write_bytes(b)
    import shutil
    shutil.copyfile('Coleccionable-32.glb',out/'Coleccionable-32.glb')
    if Path('juego').is_dir():shutil.copytree('juego',out/'juego',dirs_exist_ok=True)
    print('Publicación:',a['name'],estado)
