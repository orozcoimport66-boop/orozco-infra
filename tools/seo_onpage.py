#!/usr/bin/env python3
"""Auditoría on-page diaria de todas las páginas del sitemap de orozcoimport.es (Marketing → SEO → Onpage del panel).

Uso:  python3 tools/seo_onpage.py            → JSON con una entrada por página: urgencia y problemas
Reutiliza las comprobaciones de tools/seo_guias.py (modo publicar) y añade el peso de las imágenes.
Cada problema lleva gravedad (alta, media, baja), qué pasa y cómo se arregla. No cambia nada: solo lee el repositorio.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_guias import RAIZ, revisa  # noqa: E402

# Qué gravedad tiene cada tipo de fallo y cómo se arregla (por la primera coincidencia)
REGLAS = [
    ('noindex', 'alta', 'Google no la indexa aunque esté en el sitemap: quitar el noindex o sacarla del sitemap.'),
    ('canonical', 'alta', 'El canonical debe apuntar a la propia URL publicada.'),
    ('sin <title>', 'alta', 'Añadir un <title> de 50-65 caracteres con la búsqueda principal.'),
    ('JSON-LD no válido', 'alta', 'Corregir el JSON del bloque ld+json (Google lo ignora entero si no es válido).'),
    ('enlace interno', 'alta', 'Enlace roto: apuntar a una página que exista o quitarlo.'),
    ('Google Tag Manager', 'alta', 'Sin GTM, GA4 y el panel no cuentan sus visitas: añadir el bloque de GTM.'),
    ('sitemap', 'alta', 'Añadirla a sitemap.xml para que Google la descubra.'),
    ('huecos de Fran', 'alta', 'Quedan datos por rellenar en la página publicada.'),
    ('título de', 'media', 'Acortar el título a 65 caracteres como mucho: si no, Google lo corta.'),
    ('meta description', 'media', 'Dejar la descripción entre 110 y 160 caracteres, con la búsqueda y un motivo para hacer clic.'),
    ('H1', 'media', 'Debe haber un solo H1 con el tema de la página.'),
    ('imagen sin alt', 'media', 'Describir la imagen en el alt (ayuda a Google Imágenes y a la accesibilidad).'),
    ('pesa', 'media', 'Comprimir la imagen o pasarla a WebP/AVIF: ralentiza la carga en móvil.'),
    ('og:image no está', 'media', 'La imagen para compartir no existe: subirla o cambiar la ruta.'),
    ('falta JSON-LD', 'baja', 'Añadir el dato estructurado que falta (mejora cómo sale en Google).'),
    ('sin width/height', 'baja', 'Poner width y height a la imagen para que la página no salte al cargar.'),
    ('og:', 'baja', 'Completar las etiquetas para compartir en redes (Open Graph): sin ellas el enlace sale sin título o imagen.'),
    ('twitter', 'baja', 'Añadir la etiqueta twitter:card para que el enlace se vea bien al compartirlo.'),
    ('formato', 'baja', 'Pasar la imagen a WebP o AVIF: pesa menos con la misma calidad.'),
]
ORDEN = {'alta': 0, 'media': 1, 'baja': 2}


def clasifica(texto):
    for clave, grav, como in REGLAS:
        if clave.lower() in texto.lower():
            return grav, como
    return 'baja', 'Revisar y corregir si aporta.'


def imagenes(html):
    """Peso de las imágenes locales que carga la página."""
    out = []
    for src in sorted(set(re.findall(r'<img\b[^>]*\bsrc="(/[^"?#]+)"', html))):
        p = os.path.join(RAIZ, src.lstrip('/'))
        if not os.path.isfile(p):
            continue
        kb = os.path.getsize(p) / 1024
        if kb > 400:
            out.append(f'la imagen {src} pesa {kb:.0f} KB')
        elif kb > 150 and src.lower().endswith(('.jpg', '.jpeg', '.png')):
            out.append(f'la imagen {src} ({kb:.0f} KB) está en formato {src.rsplit(".", 1)[1]}')
    return out


def main():
    sitemap = open(os.path.join(RAIZ, 'sitemap.xml'), encoding='utf-8').read()
    resultado = []
    for url in re.findall(r'<loc>(.*?)</loc>', sitemap):
        ruta = re.sub(r'^https?://[^/]+', '', url).rstrip('/') or '/'
        fichero = os.path.join(RAIZ, ruta.lstrip('/'), 'index.html')
        if not os.path.isfile(fichero):
            resultado.append({'pagina': ruta, 'urgencia': 'alta', 'problemas': [{'gravedad': 'alta', 'texto': 'está en el sitemap pero no existe en el repositorio', 'como': 'Publicarla o sacarla del sitemap.'}]})
            continue
        fallos, avisos = revisa(fichero, True)
        html = open(fichero, encoding='utf-8').read()
        if ruta == '/':
            # seo_guias calcula la URL de la home como «/./»: se quitan esas comprobaciones y se hacen aquí
            fallos = [f for f in fallos if '/./' not in f and 'sitemap.xml' not in f and 'og:url distinto' not in f]
            avisos = [f for f in avisos if 'og:url distinto' not in f]
            canon = re.search(r'<link rel="canonical" href="(.*?)"', html)
            if not canon or canon.group(1) != 'https://orozcoimport.es/': fallos.append('canonical distinto de https://orozcoimport.es/')
        textos = fallos + avisos + imagenes(html)
        vistos, problemas = set(), []
        for t in textos:
            grav, como = clasifica(t)
            if ruta == '/' and 'falta JSON-LD' in t:
                continue  # la home lleva su propio marcado (Organization), no el de las páginas de servicio
            # Agrupa repetidos del mismo tipo (p. ej. 12 imágenes sin width/height) en una línea
            clave = re.sub(r':.*$', '', t)
            if clave in vistos and grav == 'baja':
                continue
            vistos.add(clave)
            problemas.append({'gravedad': grav, 'texto': t.replace(';', ','), 'como': como})
        problemas.sort(key=lambda p: ORDEN[p['gravedad']])
        urgencia = problemas[0]['gravedad'] if problemas else 'ok'
        resultado.append({'pagina': ruta, 'urgencia': urgencia, 'problemas': problemas})
    json.dump(resultado, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
