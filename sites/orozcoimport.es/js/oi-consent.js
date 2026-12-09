/* Orozco Import — consentimiento de cookies con Consent Mode v2 de Google (Lab MED-27, 9/12/2026).
 * Se carga ANTES de Google Tag Manager en todas las páginas con GTM.
 * 1. Por defecto todo denegado: Google solo recibe pings sin cookies y estima las conversiones (modo avanzado).
 * 2. Si la persona ya eligió (localStorage «oi_consent», 6 meses), se aplica su elección antes de que cargue GTM.
 * 3. Banner con Aceptar, Rechazar y Configurar (analítica y publicidad por separado), con el mismo peso visual.
 * 4. Publica en el dataLayer el evento «oi_consent» con oi_ads y oi_analitica, para condicionar el píxel de Meta en GTM.
 * 5. window.oiConsentEstado() → 'granted' | 'denied' | '' (publicidad), que oi-captacion.js manda con el lead.
 * 6. window.oiConsentAbrir() reabre el banner (enlace «Configurar cookies» de /cookies/).
 */
(function () {
  var CLAVE = 'oi_consent', SEIS_MESES = 182 * 24 * 3600 * 1000;
  var w = window;
  w.dataLayer = w.dataLayer || [];
  function gtag() { w.dataLayer.push(arguments); }
  w.gtag = w.gtag || gtag;

  function leer() {
    try {
      var x = JSON.parse(localStorage.getItem(CLAVE) || 'null');
      if (x && x.v === 1 && x.t && (Date.now() - x.t) < SEIS_MESES) return x;
    } catch (e) {}
    return null;
  }
  function estado(x) {
    var ads = x && x.ads ? 'granted' : 'denied';
    return {
      ad_storage: ads, ad_user_data: ads, ad_personalization: ads,
      analytics_storage: x && x.ana ? 'granted' : 'denied'
    };
  }

  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
    analytics_storage: 'denied', functionality_storage: 'granted', security_storage: 'granted',
    wait_for_update: 500
  });
  gtag('set', 'ads_data_redaction', true);
  gtag('set', 'url_passthrough', true);

  var elegido = leer();
  if (elegido) gtag('consent', 'update', estado(elegido));
  w.dataLayer.push({ event: 'oi_consent', oi_ads: !!(elegido && elegido.ads), oi_analitica: !!(elegido && elegido.ana), oi_eleccion: !!elegido });

  w.oiConsentEstado = function () {
    var x = leer();
    return x ? (x.ads ? 'granted' : 'denied') : '';
  };

  function guardar(ana, ads) {
    var x = { v: 1, t: Date.now(), ana: !!ana, ads: !!ads };
    try { localStorage.setItem(CLAVE, JSON.stringify(x)); } catch (e) {}
    gtag('consent', 'update', estado(x));
    w.dataLayer.push({ event: 'oi_consent', oi_ads: x.ads, oi_analitica: x.ana, oi_eleccion: true });
    cerrar();
  }

  var caja = null;
  function cerrar() { if (caja) { caja.remove(); caja = null; } }

  var CSS = '#oi-ck{position:fixed;left:16px;right:16px;bottom:16px;z-index:2147483000;max-width:560px;margin:0 auto;background:#0F172A;color:#E2E8F0;border-radius:16px;padding:18px 18px 16px;border:1px solid #334155;box-shadow:0 20px 50px -20px rgba(15,23,42,.7);font:400 14.5px/1.5 Inter,system-ui,-apple-system,sans-serif}' +
    '#oi-ck p{margin:0 0 12px}#oi-ck b{color:#fff;font-weight:600}#oi-ck a{color:#60A5FA}' +
    '#oi-ck .oi-ck__bt{display:flex;gap:8px;flex-wrap:wrap}' +
    '#oi-ck button{all:unset;box-sizing:border-box;flex:1 1 0;min-width:110px;text-align:center;cursor:pointer;padding:11px 14px;border-radius:10px;font:600 14px/1.2 Inter,system-ui,sans-serif;background:#1E293B;color:#fff;border:1px solid #334155}' +
    '#oi-ck button:hover{background:#273449}#oi-ck button:focus-visible{outline:2px solid #60A5FA;outline-offset:2px}' +
    '#oi-ck .oi-ck__cfg{display:none;margin:0 0 12px;border-top:1px solid #334155;padding-top:10px}' +
    '#oi-ck.cfg .oi-ck__cfg{display:block}' +
    '#oi-ck label{display:flex;gap:10px;align-items:flex-start;margin:8px 0;cursor:pointer}' +
    '#oi-ck input{all:revert;margin-top:3px;accent-color:#2563EB}' +
    '#oi-ck small{display:block;color:#94A3B8}';

  function abrir() {
    if (caja) return;
    var x = leer();
    if (!document.getElementById('oi-ck-css')) {
      var st = document.createElement('style'); st.id = 'oi-ck-css'; st.textContent = CSS; document.head.appendChild(st);
    }
    caja = document.createElement('div');
    caja.id = 'oi-ck';
    caja.setAttribute('role', 'dialog');
    caja.setAttribute('aria-label', 'Preferencias de cookies');
    caja.innerHTML =
      '<p><b>Cookies.</b> Usamos cookies propias y de Google y Meta para medir las visitas y saber qué anuncios funcionan. ' +
      'Solo las activamos si nos das permiso. <a href="/cookies/">Más información</a></p>' +
      '<div class="oi-ck__cfg">' +
      '<label><input type="checkbox" id="oi-ck-ana"' + (x && x.ana ? ' checked' : '') + '><span>Analítica<small>Contar visitas y ver cómo se usa la web.</small></span></label>' +
      '<label><input type="checkbox" id="oi-ck-ads"' + (x && x.ads ? ' checked' : '') + '><span>Publicidad<small>Medir qué anuncios de Google y Meta traen clientes.</small></span></label>' +
      '</div>' +
      '<div class="oi-ck__bt">' +
      '<button type="button" data-a="rechazar">Rechazar</button>' +
      '<button type="button" data-a="config">Configurar</button>' +
      '<button type="button" data-a="aceptar">Aceptar</button>' +
      '</div>';
    caja.addEventListener('click', function (e) {
      var a = e.target && e.target.getAttribute && e.target.getAttribute('data-a');
      if (!a) return;
      if (a === 'aceptar') guardar(true, true);
      else if (a === 'rechazar') guardar(false, false);
      else if (a === 'config') {
        if (caja.classList.contains('cfg')) {
          guardar(document.getElementById('oi-ck-ana').checked, document.getElementById('oi-ck-ads').checked);
        } else {
          caja.classList.add('cfg');
          e.target.textContent = 'Guardar selección';
        }
      }
    });
    document.body.appendChild(caja);
  }
  w.oiConsentAbrir = abrir;

  if (!elegido) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', abrir);
    else abrir();
  }
})();
