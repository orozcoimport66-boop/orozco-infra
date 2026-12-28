#!/usr/bin/env python3
"""Cambia la lista de 4 pasos de «Lo que pasa cuando nos escribes» de la home por el vídeo 3D narrado (v2: se abre con play y sonido, subtítulos y capítulos).
Uso: python3 tools/video_proceso.py   la home | python3 tools/video_proceso.py bmw golf-gti mercedes audi   esas páginas (si ya lo tienen, lo actualiza)
Medición: dataLayer oi_video (video_evento, video_percent, video_capitulo), que GTM manda a GA4.
Vídeos y carátulas: sites/orozcoimport.es/video/proceso-{ancho,movil}.{mp4,webp} y proceso.vtt"""
import os
RAIZ_WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sites', 'orozcoimport.es')
CAP = [(13.95, 'Nos cuentas qué buscas', 'Para qué quieres el coche, cuál te gusta y cuánto te quieres gastar con todo incluido.'),
       (24.95, 'Te aconsejamos de verdad', 'Te enseñamos unidades con lo bueno y lo malo. Si una no te conviene, te lo decimos.'),
       (41.5, 'Pasa tres filtros', 'El anuncio con lupa, los papeles y una revisión en persona en Alemania.'),
       (72.0, 'Decides y pagas al vendedor', 'Ves el informe completo. Si algo no te cuadra, no se compra. Si te convence, pagas el coche directamente al vendedor.'),
       (94.43, 'Viaja asegurado', 'En camión y a todo riesgo. Coordinamos la ITV y la matriculación.'),
       (104.98, 'Llega a tu puerta', 'El coche que querías, sabiendo lo que has comprado.')]
FIN, DUR = 111.83, '1:58'
caps = '\n'.join(f'''      <li class="oi-film__step"><button type="button" data-t="{t}" aria-label="Ver el capítulo {i}: {h}"><span class="oi-film__bar" aria-hidden="true"><i></i></span><span class="oi-film__n oi-num" aria-hidden="true">0{i}</span></button>
        <h3 class="oi-film__h oi-display">{h}</h3><p class="oi-film__p">{p}</p></li>''' for i, (t, h, p) in enumerate(CAP, 1))
HTML = f'''<div class="oi-film oi-reveal" id="oi-film" data-fin="{FIN}">
      <div class="oi-film__marco">
        <video playsinline preload="none" width="1600" height="900" aria-label="Vídeo narrado: cómo traemos tu coche de Alemania, del primer mensaje a tu puerta"><track kind="captions" srclang="es" label="Español" src="/video/proceso.vtt?v=3" default></video>
        <button type="button" class="oi-film__play" aria-label="Ver el vídeo del proceso, dura {DUR} y tiene sonido">
          <picture><source media="(max-width: 700px)" srcset="/video/proceso-movil.webp?v=3" width="900" height="1124"><img src="/video/proceso-ancho.webp?v=3" alt="" width="1600" height="900" loading="lazy" decoding="async"></picture>
          <span class="oi-film__cta"><span class="oi-film__ico" aria-hidden="true"><svg width="30" height="30" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></span><span><b>Mira cómo trabajamos</b><small>{DUR} · con sonido</small></span></span>
        </button>
      </div>
      <ol class="oi-film__steps">
{caps}
      </ol>
      <p class="oi-film__cred">Recreación 3D del proceso con anuncios y documentos de ejemplo. Modelo del coche: <a href="https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept" rel="noopener nofollow" target="_blank">Car Concept</a>, Eric Chadwick / DGG (<a href="https://creativecommons.org/licenses/by/4.0/deed.es" rel="noopener nofollow" target="_blank">CC BY 4.0</a>), modificado.</p>
    </div>
    <script>
    (function(){{
      var F=document.getElementById('oi-film'),v=F.querySelector('video'),b=F.querySelector('.oi-film__play'),B=[].slice.call(F.querySelectorAll('[data-t]')),T=B.map(function(x){{return +x.dataset.t}}).concat(+F.dataset.fin),listo=false,hito={{}},visto={{}},n=0,ant=-1,cap={{}},N=B.map(function(x,i){{return (i+1)+' '+x.parentNode.querySelector('h3').textContent}});
      /* Medición (GTM: evento oi_video). El % son segundos distintos vistos de verdad, no hasta dónde se salta. */
      function mide(e,pc,c){{var k=e+(pc||'')+(c||'');if(hito[k])return;hito[k]=1;(window.dataLayer=window.dataLayer||[]).push({{event:'oi_video',video_evento:e,video_title:'Proceso',video_percent:pc==null?undefined:pc,video_capitulo:c||undefined}});}}
      function cuenta(t,d){{
        var s=Math.floor(t),salto=ant<0||t<ant||t-ant>1.5;ant=t;if(salto||v.seeking)return;
        if(!visto[s]){{visto[s]=1;n++;[10,25,50,75,90].forEach(function(q){{if(n/d*100>=q)mide('video_progress',q);}});}}
        for(var i=0;i<N.length;i++)if(t>=T[i]&&t<T[i+1]){{cap[i]=cap[i]||{{}};cap[i][s]=1;if(Object.keys(cap[i]).length>=3)mide('video_capitulo',null,N[i]);}}
      }}
      v.addEventListener('ended',function(){{if(n/v.duration>=.9)mide('video_complete',100);}});
      var mq=matchMedia('(max-width: 700px)');
      function fuente(){{return mq.matches?'/video/proceso-movil.mp4?v=3':'/video/proceso-ancho.mp4?v=3'}}
      /* Al girar el móvil o cambiar el ancho: pasa al otro formato en el mismo segundo */
      var pend=null;
      function cambia(){{
        if(!listo)return;if(!pend){{pend={{t:v.currentTime,sigue:!v.paused&&!v.ended}};}}
        v.preload='auto';v.src=fuente();v.load();
      }}
      v.addEventListener('loadedmetadata',function(){{if(!pend)return;var q=pend;pend=null;v.currentTime=q.t;if(q.sigue){{var p=v.play();if(p)p.catch(function(){{}});}}}});
      if(mq.addEventListener)mq.addEventListener('change',cambia);else mq.addListener(cambia);
      function abre(t){{
        if(!listo){{listo=true;v.src=fuente();v.controls=true;F.classList.add('es-vivo');mide('video_start',0);}}
        if(t!=null){{if(v.readyState)v.currentTime=t;else v.addEventListener('loadedmetadata',function(){{v.currentTime=t}},{{once:true}});}}
        var p=v.play();if(p)p.catch(function(){{}});v.focus({{preventScroll:true}});
      }}
      b.addEventListener('click',function(){{abre()}});
      B.forEach(function(x){{x.parentNode.addEventListener('click',function(){{abre(+x.dataset.t);var r=F.getBoundingClientRect();if(r.top<0)F.scrollIntoView({{behavior:'smooth',block:'start'}});}})}});
      v.addEventListener('timeupdate',function(){{var t=v.currentTime;B.forEach(function(x,i){{x.querySelector('i').style.transform='scaleX('+Math.max(0,Math.min(1,(t-T[i])/(T[i+1]-T[i])))+')';x.parentNode.classList.toggle('es-act',t>=T[i]&&t<T[i+1]);}});if(v.duration)cuenta(t,v.duration);}});
    }})();
    </script>'''
CSS = '''
/* Vídeo 3D del proceso (tools/video_proceso.py) */
.oi-film { max-width: 1120px; margin: 0 auto; scroll-margin-top: 92px; }
.oi-film__marco { position: relative; aspect-ratio: 16 / 9; border-radius: 20px; overflow: hidden; background: #080D1B; box-shadow: 0 40px 80px -36px rgba(15,23,42,.55), 0 0 0 1px rgba(15,23,42,.08); }
.oi-film__marco video, .oi-film__marco img, .oi-film__play { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }
.oi-film__marco video::cue { background: rgba(8,13,27,.78); color: #fff; font-family: Inter, sans-serif; }
.oi-film__play { font: inherit; padding: 0; border: 0; background: none; cursor: pointer; color: #fff; text-align: left; transition: opacity .4s, visibility .4s; }
.oi-film__play img { transition: transform .8s cubic-bezier(.16,1,.3,1); }
.oi-film__play:hover img { transform: scale(1.025); }
.oi-film.es-vivo .oi-film__play { opacity: 0; visibility: hidden; }
.oi-film__cta { position: absolute; left: 40px; bottom: 40px; display: flex; align-items: center; gap: 20px; }
.oi-film__ico { width: 84px; height: 84px; flex: none; border-radius: 50%; background: #2563EB; display: grid; place-items: center; transition: background .2s, transform .3s; }
.oi-film__play:hover .oi-film__ico { background: #1D4ED8; transform: scale(1.06); }
.oi-film__cta b { display: block; font-size: 1.375rem; line-height: 1.25; font-weight: 700; }
.oi-film__cta small { display: block; margin-top: 4px; font-size: .9375rem; color: #C3CEDF; }
.oi-film__steps { list-style: none; margin: 28px 0 0; padding: 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 32px 28px; }
.oi-film__step { cursor: pointer; }
.oi-film__step button { display: block; width: 100%; padding: 8px 0 0; background: none; border: 0; text-align: left; cursor: pointer; color: inherit; }
.oi-film__bar { display: block; height: 3px; border-radius: 3px; background: #D5DDEA; overflow: hidden; }
.oi-film__bar i { display: block; height: 100%; background: #2563EB; transform: scaleX(0); transform-origin: 0 50%; }
.oi-film__n { display: block; margin-top: 14px; font-size: .8125rem; color: #64748B; }
.oi-film__h { font-size: 1.0625rem; line-height: 1.3; margin: 6px 0 6px; transition: color .25s; }
.oi-film__p { font-size: .9375rem; line-height: 1.55; color: var(--oi-text-mute); margin: 0; }
.oi-film__cred { margin: 24px 0 0; font-size: .75rem; line-height: 1.5; color: #64748B; }
.oi-film__cred a { color: inherit; }
.oi-film__step.es-act .oi-film__h, .oi-film__step.es-act .oi-film__n, .oi-film__step:hover .oi-film__h { color: #2563EB; }
.oi-film__step button:focus-visible, .oi-film__play:focus-visible { outline: 3px solid #60A5FA; outline-offset: 4px; border-radius: 6px; }
@media (max-width: 900px) { .oi-film__steps { grid-template-columns: repeat(2, 1fr); gap: 24px 20px; } }
@media (max-width: 700px) { .oi-film__marco { aspect-ratio: 4 / 5; border-radius: 16px; } .oi-film__cta { left: 22px; bottom: 24px; gap: 14px; } .oi-film__ico { width: 68px; height: 68px; } .oi-film__cta b { font-size: 1.125rem; } }
@media (max-width: 380px) { .oi-film__steps { grid-template-columns: 1fr; } }
'''
import re, sys
M = '/* PROCESO */\n'
for pag in sys.argv[1:] or ['']:   # '' = home; o bmw, golf-gti, mercedes, audi
    P = os.path.join(RAIZ_WEB, pag, 'index.html')
    h = open(P, encoding='utf-8').read()
    if 'id="oi-film"' in h:   # ya lo tiene: se actualiza
        a = h.index('<div class="oi-film oi-reveal" id="oi-film"'); z = h.index('</script>', a) + 9
        h = h[:a] + HTML + h[z:]
        a = h.index('\n/* Vídeo 3D del proceso (tools/video_proceso.py) */'); z = h.index(M, a)
        h = h[:a] + CSS + '\n' + h[z:]
    else:
        a = h.index('<ol class="oi-proc2__list">'); z = h.index('</ol>', a) + 5
        h = h[:a] + HTML + h[z:]
        assert h.count(M) == 1
        h = h.replace(M, CSS + '\n' + M)
    open(P, 'w', encoding='utf-8').write(h); print('✓ vídeo en /' + (pag + '/' if pag else ''))
