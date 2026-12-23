#!/usr/bin/env python3
"""Cambia la lista de 4 pasos de «Lo que pasa cuando nos escribes» de la home por el vídeo 3D del proceso.
Uso: python3 tools/video_proceso.py   (edita sites/orozcoimport.es/index.html, una sola vez)
Vídeos y carátulas: sites/orozcoimport.es/video/proceso-{ancho,movil}.{mp4,webp}"""
import os
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sites', 'orozcoimport.es', 'index.html')
PASOS = [(2.3, 'Empezamos por ti', 'Analizamos tu caso y te mostramos opciones reales del mercado alemán adaptadas a ti. Gratis.'),
         (7.2, 'Sin fallos ocultos', 'Inspeccionamos físicamente. Si no cumple, no te lo ofrecemos.'),
         (14.3, 'Pagas directamente al vendedor', 'Negociamos el precio por ti. Tu dinero va siempre al vendedor, nunca a nosotros.'),
         (18.6, 'Entrega en la puerta de tu casa', 'Te lo llevamos en camión asegurado a todo riesgo y te lo dejamos en tu puerta.')]
FIN = 26.0
pasos = '\n'.join(f'''      <li class="oi-film__step"><button type="button" data-t="{t}" aria-label="Ver el paso {i}: {h}"><span class="oi-film__bar" aria-hidden="true"><i></i></span><span class="oi-film__n oi-num" aria-hidden="true">0{i}</span></button>
        <h3 class="oi-film__h oi-display">{h}</h3><p class="oi-film__p">{p}</p></li>''' for i, (t, h, p) in enumerate(PASOS, 1))
HTML = f'''<div class="oi-film oi-reveal" id="oi-film" data-fin="{FIN}">
      <div class="oi-film__marco">
        <video muted playsinline loop preload="none" width="1600" height="900" aria-label="Vídeo: los cuatro pasos para traer tu coche de Alemania, de la búsqueda a la entrega en tu casa"></video>
        <picture><source media="(max-width: 700px)" srcset="/video/proceso-movil.webp" width="900" height="1125"><img src="/video/proceso-ancho.webp" alt="" width="1600" height="900" loading="lazy" decoding="async"></picture>
        <button type="button" class="oi-film__pausa" aria-label="Pausar el vídeo"><svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path class="p" d="M7 5h4v14H7zM13 5h4v14h-4z"/><path class="r" d="M8 5v14l11-7z"/></svg></button>
      </div>
      <ol class="oi-film__steps">
{pasos}
      </ol>
      <p class="oi-film__cred">Recreación 3D del proceso. Modelo del coche: <a href="https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept" rel="noopener nofollow" target="_blank">Car Concept</a>, Eric Chadwick / DGG (<a href="https://creativecommons.org/licenses/by/4.0/deed.es" rel="noopener nofollow" target="_blank">CC BY 4.0</a>), modificado.</p>
    </div>
    <script>
    (function(){{
      var F=document.getElementById('oi-film'),v=F.querySelector('video'),b=F.querySelector('.oi-film__pausa'),B=[].slice.call(F.querySelectorAll('[data-t]')),T=B.map(function(x){{return +x.dataset.t}}).concat(+F.dataset.fin);
      var calma=matchMedia('(prefers-reduced-motion: reduce)').matches,parado=calma,cargado=false;
      function carga(){{if(cargado)return;cargado=true;v.src=matchMedia('(max-width: 700px)').matches?'/video/proceso-movil.mp4':'/video/proceso-ancho.mp4';}}
      function play(){{carga();var p=v.play();if(p)p.catch(function(){{pinta()}});}}
      function pinta(){{F.classList.toggle('es-pausa',v.paused);b.setAttribute('aria-label',v.paused?'Reproducir el vídeo':'Pausar el vídeo');}}
      v.addEventListener('playing',function(){{F.classList.add('es-vivo');pinta()}});v.addEventListener('pause',pinta);
      b.addEventListener('click',function(){{if(v.paused){{parado=false;play()}}else{{parado=true;v.pause()}}}});
      B.forEach(function(x){{x.parentNode.addEventListener('click',function(){{parado=false;carga();var t=+x.dataset.t;if(v.readyState)v.currentTime=t;else v.addEventListener('loadedmetadata',function(){{v.currentTime=t}},{{once:true}});play();}})}});
      (function paso(){{var t=v.currentTime||0;B.forEach(function(x,i){{var k=Math.max(0,Math.min(1,(t-T[i])/(T[i+1]-T[i])));x.querySelector('i').style.transform='scaleX('+k+')';x.parentNode.classList.toggle('es-act',t>=T[i]&&t<T[i+1]);}});requestAnimationFrame(paso)}})();
      if('IntersectionObserver' in window){{new IntersectionObserver(function(e){{if(e[0].isIntersecting){{if(!parado)play()}}else if(!v.paused)v.pause();}},{{threshold:.35}}).observe(F.querySelector('.oi-film__marco'));}}else if(!calma)play();
      pinta();
    }})();
    </script>'''
CSS = '''
/* Vídeo 3D del proceso (tools/video_proceso.py) */
.oi-film { max-width: 1120px; margin: 0 auto; }
.oi-film__marco { position: relative; aspect-ratio: 16 / 9; border-radius: 20px; overflow: hidden; background: #080D1B; box-shadow: 0 40px 80px -36px rgba(15,23,42,.55), 0 0 0 1px rgba(15,23,42,.08); }
.oi-film__marco video, .oi-film__marco img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }
.oi-film__marco img { transition: opacity .5s; }
.oi-film.es-vivo .oi-film__marco img { opacity: 0; pointer-events: none; }
.oi-film__pausa { position: absolute; right: 16px; bottom: 16px; width: 44px; height: 44px; border-radius: 50%; border: 1px solid rgba(255,255,255,.22); background: rgba(15,23,42,.6); color: #fff; display: grid; place-items: center; cursor: pointer; transition: background .2s; }
.oi-film__pausa:hover { background: #2563EB; }
.oi-film__pausa .r, .oi-film.es-pausa .oi-film__pausa .p { display: none; }
.oi-film.es-pausa .oi-film__pausa .r { display: block; }
.oi-film__steps { list-style: none; margin: 28px 0 0; padding: 0; display: grid; grid-template-columns: repeat(4, 1fr); gap: 24px; }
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
.oi-film__step button:focus-visible, .oi-film__pausa:focus-visible { outline: 3px solid #60A5FA; outline-offset: 4px; border-radius: 6px; }
@media (max-width: 900px) { .oi-film__steps { grid-template-columns: repeat(2, 1fr); gap: 24px 20px; } }
@media (max-width: 700px) { .oi-film__marco { aspect-ratio: 4 / 5; border-radius: 16px; } }
@media (max-width: 380px) { .oi-film__steps { grid-template-columns: 1fr; } }
'''
h = open(P, encoding='utf-8').read()
if 'id="oi-film"' in h: raise SystemExit('Ya está puesto.')
a = h.index('<ol class="oi-proc2__list">'); z = h.index('</ol>', a) + 5
h = h[:a] + HTML + h[z:]
m = '/* PROCESO */\n'; assert h.count(m) == 1
h = h.replace(m, CSS + '\n' + m)
open(P, 'w', encoding='utf-8').write(h); print('✓ vídeo puesto en la home')
