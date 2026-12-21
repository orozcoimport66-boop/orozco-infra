#!/usr/bin/env python3
"""Genera la página de la calculadora del impuesto de matriculación (/calculadora-impuesto-matriculacion/)
a partir de la home, igual que tools/marcas.py con las páginas de marca.

Uso (desde la raíz del repo):
  python3 tools/calculadora.py            borrador (noindex)
  python3 tools/calculadora.py --lanzar   indexable

La calculadora es /guias/a/calc-iedmt.js (la misma de la guía de costes), con sus estilos copiados aquí
(variables propias dentro de .calc, para no chocar con las de la home). Los datos oficiales de esta página
(tipos por comunidad, depreciación, orden de precios) deben coincidir con los de calc-iedmt.js: si cambia
la orden del año, se cambian los dos (la revisión anual de enero lo recuerda).
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marcas import RAIZ, DOM, CSS as CSS_MARCAS, bloques, uno, entre, medidas, txt  # noqa: E402

SLUG = 'calculadora-impuesto-matriculacion'
URL = f'{DOM}/{SLUG}/'
LANZAR = '--lanzar' in sys.argv
e = lambda s: html.escape(s, quote=True)

TITLE = 'Calcular el impuesto de matriculación: calculadora 2026 gratis'
DESC = 'Calcula el impuesto de matriculación de tu coche importado en un minuto, con las tablas de Hacienda 2026: valor fiscal, CO₂ y comunidad. Sin dejar tus datos.'

ORDEN = 'Orden HAC/1501/2025'
BOE = 'BOE-A-2025-26357'
USO = [('Hasta 1 año', 100), ('Más de 1 año', 84), ('Más de 2 años', 67), ('Más de 3 años', 56), ('Más de 4 años', 47), ('Más de 5 años', 39),
       ('Más de 6 años', 34), ('Más de 7 años', 28), ('Más de 8 años', 24), ('Más de 9 años', 19), ('Más de 10 años', 17), ('Más de 11 años', 13), ('Más de 12 años', 10)]
# Igual que CCAA en calc-iedmt.js: tipos por tramo de CO₂ (hasta 120 · de 120 a 160 · de 160 a 200 · 200 o más)
CCAA = [('Andalucía y resto de comunidades', [0, 4.75, 9.75, 14.75]),
        ('Asturias, Islas Baleares, Cataluña y Comunidad Valenciana', [0, 4.75, 9.75, 16]),
        ('Cantabria', [0, 4.75, 9.75, 15]),
        ('Región de Murcia', [0, 4.75, 9.75, 15.9]),
        ('Canarias', [0, 3.75, 8.75, 13.75]),
        ('Ceuta y Melilla', [0, 0, 0, 0])]

pc = lambda n: (f'{n:g}'.replace('.', ',') + ' %')
eur = lambda n: f'{n:,.0f}'.replace(',', '.') + ' €'

# Ejemplo: BMW 320d Touring Auto. híbrido (tablas 2026: 42.500 €), 1.ª matriculación marzo 2021, calculado en diciembre 2026
EJ_TABLAS, EJ_PCT = 42500, 39
EJ_VM = EJ_TABLAS * EJ_PCT / 100
EJ = [(135, 4.75), (165, 9.75)]
ej = [(co2, t, EJ_VM / (1 + 0.21 + t / 100), EJ_VM / (1 + 0.21 + t / 100) * t / 100) for co2, t in EJ]

FAQ = [
    ('¿Cuánto se paga de impuesto de matriculación?',
     'Depende de las emisiones de CO₂ y de la comunidad autónoma: <strong>0 % hasta 120 g/km</strong>, 4,75 % de 120 a 160, 9,75 % de 160 a 200 y 14,75 % a partir de 200 (algo más en Asturias, Baleares, Cataluña, Comunidad Valenciana, Cantabria y Murcia, y menos en Canarias). En un coche usado importado ese porcentaje se aplica sobre su valor fiscal, no sobre lo que pagaste por él. Con la calculadora de arriba lo tienes en un minuto.'),
    ('¿Hay que pagarlo en un coche usado traído de otro país?',
     'Sí. Lo paga cualquier coche que se matricula por primera vez en España, aunque ya haya circulado en Alemania o en otro país. La diferencia con un coche nuevo es la base: en uno usado se calcula sobre el valor fiscal de las tablas de Hacienda, con la depreciación por años de uso.'),
    ('¿Qué coches no pagan impuesto de matriculación?',
     'Los que emiten 120 g/km de CO₂ o menos tributan al 0 %: la mayoría de eléctricos, muchos híbridos enchufables y bastantes coches pequeños. También están exentos los coches matriculados a nombre de personas con discapacidad para su uso exclusivo, con sus requisitos y si Hacienda lo reconoce antes (modelo 05).'),
    ('¿Cuánto paga de impuesto de matriculación una familia numerosa?',
     'La mitad: Hacienda reduce un <strong>50 % la base imponible</strong>. El coche tiene que tener entre 5 y 9 plazas, ir a nombre del padre, de la madre o de los dos, y ser para uso exclusivo de la familia. Además, tienen que haber pasado cuatro años desde el último coche con esta reducción y no puedes venderlo en los cuatro siguientes. Se pide antes de matricular, con el modelo 05. La calculadora no aplica esta reducción: divide el resultado entre dos.'),
    ('¿Qué dato de CO₂ tengo que usar?',
     'El que figura en el certificado de conformidad europeo (COC) o en la ficha técnica del coche. Para los coches homologados con el ciclo WLTP, el dato WLTP, que suele ser más alto que el antiguo NEDC. Si no lo tienes, la calculadora aplica el tipo máximo para que no te lleves sorpresas.'),
    ('¿Cuánto cuesta matricular un coche importado en España?',
     'Al impuesto de matriculación hay que sumarle la ITV (unos 150 €), la tasa de la DGT (99,77 € en 2026), las placas y el impuesto de circulación de tu ayuntamiento, que va de 0 € a unos 300 € según el municipio, la potencia fiscal y la época del año.'),
    ('¿Cómo y cuándo se paga el impuesto de matriculación?',
     'Con el <a href="/guias/modelo-576/">modelo 576</a> de la Agencia Tributaria, antes de matricular el coche en la DGT, porque la DGT pide el justificante. Si tu caso está exento o tiene reducción, se usa el modelo 05 o el 06, según el motivo. Cuando traemos un coche, lo coordinamos nosotros como parte del servicio.'),
    ('¿Qué es el valor fiscal de un coche?',
     f'Es el valor que fija Hacienda para cada modelo y versión en su orden anual de precios medios ({ORDEN}), multiplicado por un porcentaje según los años de uso. Es el mismo valor que se usa para el impuesto de transmisiones cuando compras un coche usado a un particular en España.'),
    ('¿Cuánto cuesta traer un coche de Alemania en total?',
     'Además del coche y del impuesto de matriculación, unos 3.300 € de costes fijos: transporte en camión, ITV, tasas y placas, la revisión del perito en Alemania y nuestro servicio. Lo tienes partida a partida, con casos reales, en la guía <a href="/guias/cuanto-cuesta-traer-coche-alemania/">cuánto cuesta traer un coche de Alemania</a>.'),
]

CSS = '''<style>
/* Calculadora (estilos de guias/a/guia.css, con sus variables dentro de .calc) */
.calc{--nv:#0F172A;--nv2:#1E293B;--az:#2563EB;--azc:#60A5FA;--ac:#64748B;--tx:#475569;--azf:#EFF4FF;--h:Poppins,"Segoe UI",system-ui,sans-serif;--b:Inter,system-ui,-apple-system,sans-serif;--m:"Roboto Mono",ui-monospace,monospace;
  border-radius:20px;background:#F9F9F9;color:var(--tx);padding:24px;border:1px solid #fff;box-shadow:0 30px 70px -24px rgba(0,0,0,.75),0 0 0 1px rgba(37,99,235,.25);text-align:left;font:400 16px/1.6 var(--b)}
.calc h2{color:var(--nv);margin:0;font:700 20px/1.25 var(--h);letter-spacing:-.01em}
.calc>p{margin:6px 0 0;font-size:14.5px;color:var(--tx)}
.calc label{display:block;margin-top:18px;font:600 14px/1.3 var(--b);color:var(--nv)}
.calc .fila{display:flex;align-items:center;gap:14px;margin-top:8px}
.calc input[type=range]{flex:1;accent-color:var(--az)}
.calc input[type=number]{width:100%;margin-top:8px;padding:12px 14px;border-radius:12px;border:1px solid #CBD5E1;background:#fff;color:var(--nv);font:500 16px/1 var(--m)}
.calc output{min-width:84px;text-align:right;font:500 18px/1 var(--m);color:var(--nv)}
.calc__nota{margin-top:14px!important;font-size:12.5px!important;color:var(--ac);line-height:1.5}
.calc sup{font-size:.7em;color:var(--az)}
.ci-grid{display:grid;gap:0 16px}
@media (min-width:620px){.ci-grid{grid-template-columns:1fr 1fr}}
.ci-campo{position:relative;min-width:0}
.calc .ci-campo input:not([type=range]):not([type=checkbox]),.calc .ci-campo select{width:100%;margin-top:8px;padding:12px 14px;border-radius:12px;border:1px solid #CBD5E1;background:#fff;color:var(--nv);font:500 16px/1.2 var(--b);appearance:none;-webkit-appearance:none}
.calc .ci-campo select{background-image:linear-gradient(45deg,transparent 50%,#64748B 50%),linear-gradient(135deg,#64748B 50%,transparent 50%);background-position:calc(100% - 18px) 50%,calc(100% - 13px) 50%;background-size:5px 5px;background-repeat:no-repeat;padding-right:34px}
.calc .ci-campo input:focus,.calc .ci-campo select:focus{outline:2px solid var(--az);outline-offset:1px;border-color:transparent}
.calc .ci-campo input:disabled{opacity:.55}
.calc .ci-campo input::placeholder{color:#94A3B8}
.ci-dos{display:grid;grid-template-columns:1.4fr 1fr;gap:8px}
.ci-lista{position:absolute;z-index:5;left:0;right:0;top:100%;margin:6px 0 0;padding:6px;list-style:none;background:#fff;border-radius:14px;box-shadow:0 24px 48px -12px rgba(15,23,42,.35),0 0 0 1px #E2E8F0;max-height:340px;overflow:auto}
.ci-lista li{display:grid;grid-template-columns:1fr auto;gap:2px 12px;padding:10px 12px;border-radius:10px;cursor:pointer;color:var(--tx)}
.ci-lista li b{color:var(--nv);font:600 14.5px/1.3 var(--b)}
.ci-lista li span{grid-column:1;font-size:12.5px;color:var(--ac)}
.ci-lista li em{grid-row:1/3;grid-column:2;align-self:center;font:500 14px/1 var(--m);font-style:normal;color:var(--nv)}
.ci-lista li i{color:#B45309;font-style:normal}
.ci-lista li:hover,.ci-lista li:focus{background:var(--azf);outline:none}
.ci-lista li.ci-nada{display:block;cursor:default;font-size:13.5px;color:var(--ac)}
.ci-lista li.ci-nada:hover{background:none}
.ci-elegido{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 16px;margin-top:8px;font-size:13px;color:var(--ac)}
.ci-elegido b{color:var(--nv);font:500 14px/1 var(--m)}
.ci-enlace{margin-top:10px;padding:0;border:0;background:none;color:var(--az);font:500 13.5px/1.3 var(--b);text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.calc .ci-check{display:flex;align-items:center;gap:8px;margin-top:10px;font:400 13.5px/1.3 var(--b);color:var(--tx)}
.ci-check input{width:16px;height:16px;accent-color:var(--az)}
.ci-res{margin-top:22px;border-radius:16px;background:var(--nv);padding:18px}
.ci-total small{display:block;font-size:12.5px;color:#94A3B8}
.ci-total b{display:block;margin-top:6px;font:600 36px/1 var(--m);color:#fff;letter-spacing:-.03em}
.ci-total span{display:block;margin-top:8px;font-size:13px;color:#94A3B8}
.ci-pasos{margin:16px 0 0;padding:14px 0 0;list-style:none;border-top:1px solid #334155;display:grid;gap:8px}
.ci-pasos li{display:flex;justify-content:space-between;gap:16px;font-size:13.5px;color:#CBD5E1}
.ci-pasos li b{font:500 14px/1.3 var(--m);color:#fff;white-space:nowrap}
.ci-pasos li.ci-fin{padding-top:8px;border-top:1px dashed #334155}
.ci-pasos li.ci-vacio{display:block;color:#94A3B8}
.ci-extra{margin-top:14px!important;font-size:14px!important;color:#E2E8F0}
.ci-extra b{color:#fff}
.ci-extra a{color:var(--azc);font-weight:600}
.oi-hero__fan-col.oi-calc-col{justify-content:center}
.oi-hero__fan-col.oi-calc-col .calc{width:100%}
@media (max-width:600px){.calc{padding:18px}}
/* el enlace al formulario del resultado se ve como botón */
.calc .ci-extra a{display:flex;align-items:center;justify-content:center;text-align:center;width:100%;min-height:52px;margin-top:14px;padding:14px 20px;border-radius:4px;background:#2563EB;color:#fff;font-family:var(--b);font-weight:600;font-size:15px;text-decoration:none;box-shadow:0 8px 24px rgba(37,99,235,.35);transition:background .3s}
.calc .ci-extra a:hover{background:#1D4ED8}
/* reserva el alto de la calculadora antes de que el script la pinte (evita el salto de diseño, CLS) */
[data-calc-iedmt]{min-height:640px}
@media (max-width:1023px){[data-calc-iedmt]{min-height:670px}}
@media (max-width:600px){[data-calc-iedmt]{min-height:810px}}
@media (max-width:420px){[data-calc-iedmt]{min-height:900px}}
/* Contenido de la página */
.oi-info{background:var(--oi-bg-light);color:var(--oi-text-dark);padding:112px 28px;border-bottom:1px solid var(--oi-line-light)}
.oi-info--paper{background:var(--oi-bg-paper)}
.oi-info__in{max-width:880px;margin:0 auto}
.oi-info h2{font-size:clamp(1.875rem,3.6vw,2.75rem);line-height:1.1;font-weight:700;color:var(--oi-text-dark);margin:14px 0 0}
.oi-info h2 em{color:var(--oi-blue)}
.oi-info h3{font-family:var(--font-display);font-size:1.1875rem;font-weight:700;color:var(--oi-text-dark);margin:36px 0 0}
.oi-info p{font-size:1.0625rem;line-height:1.7;color:var(--oi-text-body);margin:16px 0 0}
.oi-info p a,.oi-info li a{color:var(--oi-blue)}
.oi-pasos{list-style:none;padding:0;margin:28px 0 0;display:grid;gap:14px;counter-reset:p}
.oi-pasos li{counter-increment:p;display:grid;grid-template-columns:40px 1fr;gap:4px 16px;padding:18px 20px;border-radius:14px;background:#fff;border:1px solid var(--oi-line-light)}
.oi-pasos li::before{content:counter(p);grid-row:span 2;width:36px;height:36px;border-radius:50%;background:var(--oi-blue);color:#fff;display:grid;place-items:center;font:700 15px/1 var(--font-display)}
.oi-pasos b{font-family:var(--font-display);font-size:1.0625rem;color:var(--oi-text-dark)}
.oi-pasos span{font-size:1rem;line-height:1.6;color:var(--oi-text-body)}
.oi-formula{margin:24px 0 0;padding:18px 20px;border-radius:14px;background:var(--oi-bg-deep);color:#E2E8F0;font:500 15px/1.8 var(--font-mono);overflow-x:auto}
.oi-formula b{color:#fff}
.oi-tabla-w{margin-top:24px;overflow-x:auto;border:1px solid var(--oi-line-light);border-radius:14px;background:#fff}
.oi-tabla{width:100%;border-collapse:collapse;font-size:.9375rem;min-width:560px}
.oi-tabla th,.oi-tabla td{padding:12px 14px;text-align:left;border-bottom:1px solid var(--oi-line-light);vertical-align:top}
.oi-tabla thead th{font:600 .75rem/1.3 var(--font-mono);letter-spacing:.06em;text-transform:uppercase;color:var(--oi-text-soft);background:var(--oi-bg-paper)}
.oi-tabla td.n,.oi-tabla th.n{text-align:right;font-family:var(--font-mono);white-space:nowrap}
.oi-tabla tbody tr:last-child td{border-bottom:0}
.oi-tabla tr.tot td{font-weight:700;color:var(--oi-text-dark)}
.oi-tabla--uso{min-width:0}
.oi-fuente{font-size:.875rem!important;color:var(--oi-text-soft)!important}
@media (max-width:600px){.oi-info{padding:72px 20px}}
</style>
'''

CHECK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def secciones():
    filas_ccaa = ''.join(f'<tr><td>{n}</td>' + ''.join(f'<td class="n">{pc(t)}</td>' for t in ts) + '</tr>' for n, ts in CCAA)
    filas_uso = ''.join(f'<tr><td>{a}</td><td class="n">{p} %</td></tr>' for a, p in USO)
    filas_ej = ''.join(f'<tr><td>Con {co2} g/km de CO₂ (tipo {pc(t)})</td><td class="n">{eur(bi)}</td><td class="n">{eur(c)}</td></tr>' for co2, t, bi, c in ej)
    return f'''<!-- ============================================================
     CÓMO SE CALCULA
     ============================================================ -->

<section class="oi-info" id="como-se-calcula">
  <div class="oi-info__in oi-reveal">
    <p class="oi-eyebrow">Cómo se calcula</p>
    <h2 class="oi-display">Cómo calcular el impuesto de matriculación<br><em>de un coche importado.</em></h2>
    <p>El impuesto no se calcula sobre lo que pagas por el coche, sino sobre su valor fiscal. En un coche usado que viene de otro país, Hacienda no mira la factura: usa su propio valor para cada modelo y versión, le aplica la depreciación por años y, sobre eso, el tipo que toca según las emisiones. Son tres pasos.</p>
    <ol class="oi-pasos">
      <li><b>Precio de tablas</b><span>El valor de ese modelo y versión como si fuera nuevo, según las tablas oficiales de Hacienda de este año ({ORDEN}).</span></li>
      <li><b>Depreciación por años de uso</b><span>Se multiplica por un porcentaje que baja con la edad del coche: del 100 % el primer año al 10 % a partir de los 12 años.</span></li>
      <li><b>Tipo según CO₂ y comunidad</b><span>Al resultado, quitando los impuestos que ya lleva dentro, se le aplica el tipo: del 0 % al 14,75 % según las emisiones (o hasta el 16 % en algunas comunidades).</span></li>
    </ol>
    <div class="oi-formula" role="note">
      <b>Valor fiscal</b> = precio de tablas × % por años de uso<br>
      <b>Base imponible</b> = valor fiscal ÷ (1 + IVA + tipo del impuesto)<br>
      <b>Impuesto</b> = base imponible × tipo del impuesto
    </div>
    <h3>Un ejemplo real con las tablas de 2026</h3>
    <p>Un BMW 320d Touring automático (híbrido ligero), matriculado por primera vez en marzo de 2021, que se matricula en España en diciembre de 2026. Precio de tablas: <strong>{eur(EJ_TABLAS)}</strong>. Tiene más de 5 años, así que se aplica el {EJ_PCT} %: valor fiscal de <strong>{eur(EJ_VM)}</strong>.</p>
    <div class="oi-tabla-w">
      <table class="oi-tabla">
        <thead><tr><th scope="col">Emisiones del coche</th><th scope="col" class="n">Base imponible</th><th scope="col" class="n">Impuesto</th></tr></thead>
        <tbody>{filas_ej}</tbody>
      </table>
    </div>
    <p>El mismo coche paga el doble si emite 30 g/km más. Por eso conviene mirar el CO₂ antes de elegir versión.</p>
  </div>
</section>


<!-- ============================================================
     TIPOS POR COMUNIDAD
     ============================================================ -->

<section class="oi-info oi-info--paper" id="tipos">
  <div class="oi-info__in oi-reveal">
    <p class="oi-eyebrow">Tipos 2026</p>
    <h2 class="oi-display">Tramos del impuesto de matriculación<br><em>según el CO₂ y tu comunidad.</em></h2>
    <p>Las comunidades pueden subir el tipo del tramo más alto. Estos son los de 2026 para turismos, según las emisiones de CO₂ homologadas:</p>
    <div class="oi-tabla-w">
      <table class="oi-tabla">
        <thead><tr><th scope="col">Comunidad autónoma</th><th scope="col" class="n">Hasta 120 g/km</th><th scope="col" class="n">De 120 a 160</th><th scope="col" class="n">De 160 a 200</th><th scope="col" class="n">200 o más</th></tr></thead>
        <tbody>{filas_ccaa}</tbody>
      </table>
    </div>
    <p class="oi-fuente">Fuente: Ley 38/1992, de Impuestos Especiales (artículo 70), y tipos aprobados por cada comunidad autónoma, según la Agencia Tributaria.</p>
    <h3>Depreciación por años de uso</h3>
    <p>El porcentaje que se aplica al precio de tablas según el tiempo desde la primera matriculación del coche, en cualquier país:</p>
    <div class="oi-tabla-w" style="max-width:440px">
      <table class="oi-tabla oi-tabla--uso">
        <thead><tr><th scope="col">Años de uso</th><th scope="col" class="n">Porcentaje</th></tr></thead>
        <tbody>{filas_uso}</tbody>
      </table>
    </div>
    <p class="oi-fuente">Fuente: {ORDEN}, de precios medios de venta de vehículos ({BOE}).</p>
  </div>
</section>


<!-- ============================================================
     VALOR FISCAL Y MODELO 576
     ============================================================ -->

<section class="oi-info" id="valor-fiscal">
  <div class="oi-info__in oi-reveal">
    <p class="oi-eyebrow">Valor fiscal y modelo 576</p>
    <h2 class="oi-display">De dónde sale el valor fiscal<br><em>y cómo se paga el impuesto de matriculación.</em></h2>
    <h3>Las tablas de Hacienda</h3>
    <p>Cada año Hacienda publica en el BOE una orden con el precio medio de venta de cada modelo y versión de coche: este año es la {ORDEN}. La calculadora busca tu versión en esas tablas por marca, año y modelo. Es el mismo valor fiscal que se usa para el impuesto de transmisiones cuando compras un coche usado a un particular en España.</p>
    <h3>El modelo 576</h3>
    <p>El impuesto se declara y se paga con el modelo 576 de la Agencia Tributaria, antes de matricular el coche, porque la DGT pide el justificante para darle la matrícula española. Las familias numerosas (reducción del 50 % de la base) y las personas con discapacidad (exención) tienen que pedirlo antes con el modelo 05. Otras exenciones, como algunos traslados de residencia, se declaran con el modelo 06. Qué datos pide, cómo se rellena y un 576 real de un cliente, en la guía <a href="/guias/modelo-576/">modelo 576 paso a paso</a>.</p>
    <p>Cuando traemos un coche de Alemania, el impuesto, la ITV y la matrícula los coordinamos nosotros como parte del servicio: los trámites oficiales los realizan el organismo o la empresa autorizada correspondiente, y tú no tienes que ir a ningún sitio. Lo que pagas y todo lo demás lo tienes en la guía <a href="/guias/cuanto-cuesta-traer-coche-alemania/">cuánto cuesta traer un coche de Alemania</a>.</p>
  </div>
</section>


'''


def ld(preguntas):
    g = [
        {'@type': 'WebApplication', '@id': URL + '#calculadora', 'name': 'Calculadora del impuesto de matriculación',
         'description': DESC, 'url': URL, 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Cualquiera (navegador web)',
         'inLanguage': 'es', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'},
         'publisher': {'@type': 'Organization', '@id': f'{DOM}/#empresa', 'name': 'Orozco Import', 'url': DOM + '/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Inicio', 'item': DOM + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Calculadora del impuesto de matriculación', 'item': URL}]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': txt(a)}} for q, a in preguntas]},
    ]
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, indent=2)


def main():
    home = open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read()
    cabeza, b, orden = bloques(home)

    h = cabeza
    h = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{e(DESC)}" />', h)
    h = uno(h, '<meta name="robots" content="index, follow" />', f'<meta name="robots" content="{"index, follow, max-image-preview:large" if LANZAR else "noindex, follow"}" />')
    h = uno(h, '<link rel="canonical" href="https://orozcoimport.es/" />', f'<link rel="canonical" href="{URL}" />')
    h = re.sub(r'<meta property="og:title" content="[^"]*" />', '<meta property="og:title" content="Calculadora del impuesto de matriculación 2026" />', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="{e(DESC)}" />', h)
    h = uno(h, 'content="https://orozcoimport.es/og/home.jpg"', f'content="{DOM}/og/calculadora.jpg"')
    h = uno(h, '<meta property="og:url" content="https://orozcoimport.es/" />',
            f'<meta property="og:url" content="{URL}" />')
    h = re.sub(r'<title>[^<]*</title>', f'<title>{e(TITLE)}</title>', h)
    a = h.find('  <!-- Schema.org LocalBusiness -->'); z = h.find('  <link rel="preload"')
    if a < 0 or z < a:
        raise SystemExit('No encuentro el JSON-LD de la home')
    h = h[:a] + f'  <script type="application/ld+json">\n{ld(FAQ)}\n  </script>\n\n' + h[z:]
    # los huecos de Fran y la rejilla de modelos de las páginas de marca no hacen falta, pero sí los estilos comunes
    h = uno(h, '</head>', CSS_MARCAS + CSS + '</head>')

    nav = uno(b['NAV'], '>Cuéntanos qué buscas</a>', '>Te lo calculamos</a>')

    hero = b['HERO']
    hero = uno(hero, '<span>Desde 2017 · <span class="oi-num">+400</span> importaciones</span>', '<span>Tablas oficiales de Hacienda 2026</span>')
    hero = re.sub(r'(<h1 class="oi-hero__title oi-display">).*?(</h1>)', lambda m: m.group(1) + '\n          Calculadora del impuesto de matriculación<br>\n          <span class="oi-hero__title-accent">de tu coche importado.</span>\n        ' + m.group(2), hero, count=1, flags=re.S)
    hero = re.sub(r'(<p class="oi-hero__subtitle">).*?(</p>)', lambda m: m.group(1) + '\n          Elige marca, modelo y año y te decimos cuánto pagarás, con el valor fiscal de Hacienda, la depreciación por años y el tipo de tu comunidad. Gratis y sin dejar tus datos.\n        ' + m.group(2), hero, count=1, flags=re.S)
    hero = uno(hero, '<a href="#contacto" class="oi-cta-primary" id="oi-hero-cta">\n            <span>Cuéntanos qué buscas</span>',
               '<a href="#contacto" class="oi-cta-primary" id="oi-hero-cta">\n            <span>Calcular el precio total</span>')
    # la columna del abanico pasa a ser la calculadora, y se quita la franja de marcas
    a = hero.find('<div class="oi-hero__fan-col">')
    z = hero.find('<p class="oi-fan__hint">')
    z = hero.find('</div>', z)  # cierre de .oi-hero__fan-col
    if a < 0 or z < 0:
        raise SystemExit('No encuentro la columna del abanico en el hero de la home')
    calc = ('<div class="oi-hero__fan-col oi-calc-col">\n        <div class="calc" id="calcula">\n'
            '          <h2>Calcula tu impuesto de matriculación</h2>\n          <p>Con las tablas oficiales de 2026. Si no encuentras tu versión, puedes poner el precio a mano.</p>\n'
            '          <div data-calc-iedmt></div>\n        </div>\n      ')
    hero = hero[:a] + calc + hero[z:]
    a, z = entre(hero, '    <div class="oi-hero__brands">', '      </div>\n    </div>\n')
    hero = hero[:a] + hero[z:]
    hero = uno(hero, '<div class="oi-hero__stars" aria-label=', '<div class="oi-hero__stars" role="img" aria-label=')

    faq = b['FAQ — SEO AMPLIADO']
    faq = re.sub(r'(<h2 class="oi-faq__title oi-display">).*?(</h2>)', lambda m: m.group(1) + '\n        Preguntas frecuentes<br>\n        <em>sobre el impuesto de matriculación.</em>\n      ' + m.group(2), faq, count=1, flags=re.S)
    items = ''.join(f'''
      <details class="oi-faq__item oi-reveal">
        <summary class="oi-faq__question">
          <span class="oi-faq__question-num oi-num">{i:02d}</span>
          <span class="oi-faq__question-text">{e(q)}</span>
          <span class="oi-faq__icon" aria-hidden="true"></span>
        </summary>
        <div class="oi-faq__answer">
          <p>{r}</p>
        </div>
      </details>
''' for i, (q, r) in enumerate(FAQ, 1))
    a, z = entre(faq, '<div class="oi-faq__list">', '\n    </div>\n  </div>\n</section>')
    faq = faq[:a] + '<div class="oi-faq__list">\n' + items + '\n    </div>\n  </div>\n</section>' + faq[z:]

    form = b['FORMULARIO']
    form = uno(form, '<section class="oi-form" id="contacto">', '<span id="form"></span>\n<section class="oi-form" id="contacto">')
    form = uno(form, '<h2 class="oi-form__title oi-display">¿Qué coche buscas?<br>', '<h2 class="oi-form__title oi-display">¿Lo traes de Alemania?<br>')
    form = re.sub(r'(<h2 class="oi-form__title oi-display">¿Lo traes de Alemania\?<br>\s*<em>)[^<]*(</em>)', r'\1Te calculamos el total puesto en tu casa.\2', form, count=1)
    for k, v in (('utm-source', 'google'), ('utm-medium', 'organic'), ('utm-campaign', 'home-seo')):
        form = re.sub(rf'(id="oi-{k}"\s+name="[a-z_]+"\s+value=")' + v + '"', r'\1"', form)

    pie = b['FOOTER SEO'].replace('href="#servicios"', 'href="/#servicios"')
    pie = uno(pie, '<a href="/guias/" class="oi-footer__link">Guías para importar un coche</a>',
              '<a href="/guias/cuanto-cuesta-traer-coche-alemania/" class="oi-footer__link">Cuánto cuesta traer un coche de Alemania</a>\n          <a href="/guias/" class="oi-footer__link">Guías para importar un coche</a>')

    cuerpo = (nav + '<main>\n\n' + hero + b['TRUST TICKER'] + secciones() + b['TESTIMONIOS + CASOS REALES'] + faq + form + '</main>\n\n')
    resto = pie + ''.join(b[k] for k in orden[orden.index('FOOTER SEO') + 1:])
    resto, n = re.subn(r'(<script src="/js/oi-captacion\.js\?v=\d+"></script>)', r'\1\n<script src="/guias/a/calc-iedmt.js?v=2" defer></script>', resto)
    assert n == 1, 'no encuentro oi-captacion.js en la home'
    out = medidas(h + cuerpo + resto)
    assert out.count('<h1') == 1
    os.makedirs(os.path.join(RAIZ, SLUG), exist_ok=True)
    open(os.path.join(RAIZ, SLUG, 'index.html'), 'w', encoding='utf-8').write(out)
    print(f'✓ /{SLUG}/ ({"indexable" if LANZAR else "borrador, noindex"})')


if __name__ == '__main__':
    main()
