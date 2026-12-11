/* Marejada · Recepción 24 h — modo automático
   Para webs que no llevan window.MAREJADA_CHAT escrito a mano: saca los datos
   del propio HTML (JSON-LD, enlaces de WhatsApp, teléfono, Booksy, Instagram,
   Google Maps y color del tema) y carga chat.js. Precios nunca: si no están
   confirmados, el chat se lo pasa al negocio. */
(function () {
  var ME = (document.currentScript && document.currentScript.src) || '/chat-auto.js';
  if (window.MAREJADA_CHAT || document.getElementById('mjc')) return;
  var C = {}, d = document;
  function q(sel) { return d.querySelector(sel); }
  function digits(s) { return String(s || '').replace(/\D/g, ''); }

  // JSON-LD
  var ld = null;
  [].slice.call(d.querySelectorAll('script[type="application/ld+json"]')).some(function (s) {
    try {
      var j = JSON.parse(s.textContent);
      var list = Array.isArray(j) ? j : (j['@graph'] || [j]);
      return list.some(function (x) { if (x && x.name && (x.address || x.telephone)) { ld = x; return true; } });
    } catch (e) { return false; }
  });
  var title = (d.title || '').split(/[·|–-]/)[0].trim();
  C.nombre = (ld && ld.name) || title || location.hostname;
  C.corto = C.nombre.replace(/^(restaurante|bar|barber[ií]a|peluquer[ií]a|cl[ií]nica|taberna|cafeter[ií]a)\s+/i, '');
  if (ld && ld.address) {
    var a = ld.address;
    C.direccion = typeof a === 'string' ? a : [a.streetAddress, a.addressLocality].filter(Boolean).join(', ');
  }

  // tipo
  var t = ((ld && [].concat(ld['@type']).join(' ')) || '') + ' ' + d.title + ' ' + C.nombre;
  var tipos = [[/veterinar/i, 'veterinaria'], [/canin|dog|perr/i, 'canina'], [/barber/i, 'barberia'], [/u[ñn]as|nail/i, 'unas'],
    [/est[eé]tica|beauty|belleza|spa/i, 'estetica'], [/hair|peluquer|salon/i, 'peluqueria'], [/fisio|physio|podolog|clinic/i, 'fisio'],
    [/taller|motor|auto|car repair/i, 'taller'], [/caf[eé]|confiter|pasteler|bakery|obrador|helad/i, 'cafeteria'],
    [/restaur|bar\b|taberna|asador|tapas|burger|shoarma|kebab|txoko|food|pub/i, 'restaurante'], [/gym|gimnas|pilates|fitness/i, 'gimnasio']];
  for (var i = 0; i < tipos.length; i++) if (tipos[i][0].test(t)) { C.tipo = tipos[i][1]; break; }

  // contacto
  var wa = q('a[href*="wa.me/"], a[href*="api.whatsapp.com/send"], a[href*="whatsapp.com/send"]');
  if (wa) {
    var h = wa.getAttribute('href'), m = h.match(/wa\.me\/(\d+)/) || h.match(/phone=(\d+)/);
    if (m) C.wa = m[1];
  }
  var tel = q('a[href^="tel:"]');
  if (tel) C.tel = tel.getAttribute('href').slice(4).replace(/^\+34/, '').trim();
  else if (ld && ld.telephone) C.tel = String(ld.telephone).replace(/^\+34/, '').trim();
  if (C.tel) { var dg = digits(C.tel); if (dg.length === 9) C.tel = dg.replace(/(\d{3})(\d{2})(\d{2})(\d{2})/, '$1 $2 $3 $4'); }
  var bk = q('a[href*="booksy.com"]'); if (bk) C.booksy = bk.href;
  var ig = q('a[href*="instagram.com"]'); if (ig) C.ig = ig.href;
  var mp = q('a[href*="google.com/maps"], a[href*="maps.app.goo.gl"], a[href*="goo.gl/maps"]'); if (mp) C.maps = mp.href;

  // horario desde JSON-LD
  var DAY = { mo: 1, tu: 2, we: 3, th: 4, fr: 5, sa: 6, su: 0, monday: 1, tuesday: 2, wednesday: 3, thursday: 4, friday: 5, saturday: 6, sunday: 0 };
  function mins(s) { var p = String(s).split(':'); return (+p[0]) * 60 + (+p[1] || 0); }
  function range(a, b) { var o = [], x = DAY[a], y = DAY[b]; if (x == null || y == null) return o; for (var k = 0; k < 7; k++) { var v = (x + k) % 7; o.push(v); if (v === y) break; } return o; }
  var H = null;
  if (ld && ld.openingHoursSpecification) {
    H = { 0: [], 1: [], 2: [], 3: [], 4: [], 5: [], 6: [] };
    [].concat(ld.openingHoursSpecification).forEach(function (s) {
      if (!s || !s.opens || !s.closes) return;
      [].concat(s.dayOfWeek || []).forEach(function (dw) {
        var k = DAY[String(dw).split('/').pop().toLowerCase()];
        if (k != null && s.opens !== s.closes) H[k].push([mins(s.opens), mins(s.closes) === 0 ? 1440 : mins(s.closes)]);
      });
    });
  } else if (ld && ld.openingHours) {
    H = { 0: [], 1: [], 2: [], 3: [], 4: [], 5: [], 6: [] };
    [].concat(ld.openingHours).forEach(function (s) {
      var m = String(s).match(/^([A-Za-z,\- ]+)\s+(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})$/); if (!m) return;
      m[1].toLowerCase().split(',').forEach(function (part) {
        var p = part.trim().split('-'), days = p.length > 1 ? range(p[0].trim(), p[1].trim()) : [DAY[p[0].trim()]];
        days.forEach(function (k) { if (k != null) H[k].push([mins(m[2]), mins(m[3]) === 0 ? 1440 : mins(m[3])]); });
      });
    });
  }
  if (H && Object.keys(H).some(function (k) { return H[k].length; })) C.horario = H;

  // color
  var th = q('meta[name="theme-color"]');
  if (th && /^#[0-9a-f]{3,8}$/i.test(th.content)) C.color = { accent: th.content };

  if (!C.wa && !C.tel && !C.booksy && !C.ig) return; // sin forma de contacto, no se pone chat
  window.MAREJADA_CHAT = C;
  var s = d.createElement('script'); s.src = ME.replace(/chat-auto\.js(\?.*)?$/, 'chat.js'); s.defer = true; d.body.appendChild(s);
})();
