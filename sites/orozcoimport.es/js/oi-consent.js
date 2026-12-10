/* Orozco Import — consentimiento de cookies con Consent Mode v2 de Google (Lab MED-27, 9/12/2026).
 * Se carga ANTES de Google Tag Manager en todas las páginas con GTM.
 * 1. Por defecto todo denegado: Google solo recibe pings sin cookies y estima las conversiones (modo avanzado).
 * 2. Si la persona ya eligió (localStorage «oi_consent», 6 meses), se aplica su elección antes de que cargue GTM.
 * 3. Aviso centrado con fondo difuminado: Rechazar y Aceptar del mismo tamaño y «Elegir qué acepto» (analítica y publicidad).
 * 4. Publica en el dataLayer «oi_consent» (con oi_ads y oi_analitica) y, si hay permiso, «oi_consent_analitica» y «oi_consent_ads»:
 *    en GTM, Clarity se activa con el primero y el píxel de Meta con el segundo.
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
  if (elegido && elegido.ana) w.dataLayer.push({ event: 'oi_consent_analitica' });
  if (elegido && elegido.ads) w.dataLayer.push({ event: 'oi_consent_ads' });

  w.oiConsentEstado = function () {
    var x = leer();
    return x ? (x.ads ? 'granted' : 'denied') : '';
  };

  function guardar(ana, ads) {
    var x = { v: 1, t: Date.now(), ana: !!ana, ads: !!ads };
    try { localStorage.setItem(CLAVE, JSON.stringify(x)); } catch (e) {}
    gtag('consent', 'update', estado(x));
    w.dataLayer.push({ event: 'oi_consent', oi_ads: x.ads, oi_analitica: x.ana, oi_eleccion: true });
    if (x.ana) w.dataLayer.push({ event: 'oi_consent_analitica' });
    if (x.ads) w.dataLayer.push({ event: 'oi_consent_ads' });
    cerrar();
  }

  var caja = null;
  function cerrar() { if (caja) { caja.remove(); caja = null; } }

  var CSS = '#oi-ck{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(2,6,23,.55);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);font:400 15px/1.55 Inter,system-ui,-apple-system,sans-serif}' +
    '#oi-ck .oi-ck__c{width:100%;max-width:430px;background:#0B1120;color:#CBD5E1;border:1px solid #1E293B;border-radius:18px;padding:22px 22px 16px;box-shadow:0 30px 80px -20px rgba(0,0,0,.7)}' +
    '#oi-ck .oi-ck__ico{width:40px;height:40px;border-radius:12px;background:#172554;color:#93C5FD;display:flex;align-items:center;justify-content:center;margin-bottom:14px}' +
    '#oi-ck h2{all:unset;display:block;color:#fff;font:700 19px/1.3 Poppins,Inter,system-ui,sans-serif;margin:0 0 6px}' +
    '#oi-ck p{margin:0 0 18px}#oi-ck a{color:#93C5FD;text-decoration:underline}' +
    '#oi-ck .oi-ck__bt{display:flex;gap:10px}' +
    '#oi-ck button{all:unset;box-sizing:border-box;flex:1 1 0;text-align:center;cursor:pointer;padding:14px 12px;border-radius:12px;font:600 15px/1.2 Inter,system-ui,sans-serif;color:#fff}' +
    '#oi-ck .oi-ck__no{border:1px solid #475569;background:transparent}#oi-ck .oi-ck__no:hover{background:#111827}' +
    '#oi-ck .oi-ck__si{background:#2563EB}#oi-ck .oi-ck__si:hover{background:#1D4ED8}' +
    '#oi-ck button:focus-visible{outline:2px solid #93C5FD;outline-offset:2px}' +
    '#oi-ck .oi-ck__elegir{display:block;flex:none;margin:12px auto 0;padding:4px 8px;font:500 13.5px/1.2 Inter,system-ui,sans-serif;color:#94A3B8;text-decoration:underline}' +
    '#oi-ck .oi-ck__cfg{display:none;margin:0 0 16px;border-top:1px solid #1E293B;padding-top:8px}' +
    '#oi-ck.cfg .oi-ck__cfg{display:block}#oi-ck.cfg .oi-ck__elegir{display:none}' +
    '#oi-ck label{display:flex;gap:10px;align-items:flex-start;margin:10px 0;cursor:pointer;color:#E2E8F0}' +
    '#oi-ck input{all:revert;margin-top:4px;accent-color:#2563EB}' +
    '#oi-ck small{display:block;color:#94A3B8;font-size:13px}';

  var ICONO = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.5A9 9 0 1 1 11.5 3a3 3 0 0 0 3.5 3.5 3 3 0 0 0 3.5 3.5 3 3 0 0 0 2.5 2.5z"/><circle cx="8.5" cy="10.5" r=".6" fill="currentColor"/><circle cx="12" cy="15.5" r=".6" fill="currentColor"/><circle cx="16" cy="13" r=".6" fill="currentColor"/><circle cx="8" cy="15" r=".6" fill="currentColor"/></svg>';

  function abrir() {
    if (caja) return;
    var x = leer();
    if (!document.getElementById('oi-ck-css')) {
      var st = document.createElement('style'); st.id = 'oi-ck-css'; st.textContent = CSS; document.head.appendChild(st);
    }
    caja = document.createElement('div');
    caja.id = 'oi-ck';
    caja.innerHTML =
      '<div class="oi-ck__c" role="dialog" aria-modal="true" aria-labelledby="oi-ck-t">' +
      '<div class="oi-ck__ico">' + ICONO + '</div>' +
      '<h2 id="oi-ck-t">Antes de empezar</h2>' +
      '<p>Usamos cookies para saber qué anuncios nos traen clientes y no enseñarte veinte veces el mismo. Nada más. Tú decides. <a href="/cookies/">Más detalle</a>.</p>' +
      '<div class="oi-ck__cfg">' +
      '<label><input type="checkbox" id="oi-ck-ana"' + (x && x.ana ? ' checked' : '') + '><span>Analítica<small>Contar visitas y ver cómo se usa la web.</small></span></label>' +
      '<label><input type="checkbox" id="oi-ck-ads"' + (x && x.ads ? ' checked' : '') + '><span>Publicidad<small>Medir qué anuncios de Google y Meta traen clientes.</small></span></label>' +
      '</div>' +
      '<div class="oi-ck__bt">' +
      '<button type="button" class="oi-ck__no" data-a="rechazar">Rechazar</button>' +
      '<button type="button" class="oi-ck__si" data-a="aceptar">Aceptar</button>' +
      '</div>' +
      '<button type="button" class="oi-ck__elegir" data-a="config">Elegir qué acepto</button>' +
      '</div>';
    caja.addEventListener('click', function (e) {
      var a = e.target && e.target.getAttribute && e.target.getAttribute('data-a');
      if (!a) return;
      if (a === 'aceptar') {
        if (caja.classList.contains('cfg')) guardar(document.getElementById('oi-ck-ana').checked, document.getElementById('oi-ck-ads').checked);
        else guardar(true, true);
      } else if (a === 'rechazar') guardar(false, false);
      else if (a === 'config') {
        caja.classList.add('cfg');
        var si = caja.querySelector('.oi-ck__si'); if (si) si.textContent = 'Guardar selección';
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
