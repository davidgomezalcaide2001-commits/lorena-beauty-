/* Marejada · Recepción 24 h
   Chat automático para la web de un negocio. Responde al momento con los datos
   confirmados del negocio y, lo que no sabe, se lo pasa al dueño por WhatsApp
   (o teléfono / Booksy) con la pregunta ya escrita. Nunca se inventa nada.

   Configuración (antes de cargar este archivo):
   window.MAREJADA_CHAT = {
     nombre: 'Nombre del negocio', corto: 'Nora',      // corto = cómo se le nombra en las respuestas
     tipo: 'peluqueria' | 'unas' | 'estetica' | 'barberia' | 'canina' | 'cafeteria' | 'restaurante' | 'taller' | 'fisio' | 'hogar',
     form: '#presupuesto', formTxt: 'Pedir presupuesto',
     chips: [['💶 Precios', 'Precios']],                // opcional: botones rápidos propios   // opcional: si no hay WhatsApp ni teléfono, se manda al formulario
     wa: '34600000000', tel: '600 00 00 00', booksy: 'https://…', ig: 'https://…',
     direccion: 'Calle…, Pueblo', maps: 'https://…',
     horario: { 1:[[570,840],[1020,1230]], …, 0:[] }   // minutos desde las 00:00; o texto: 'L–V 9–14'
     servicios: [['Corte', '16 €'], ['Color', '']],    // precio vacío = no se dice
     extra: [[['aparcar','aparcamiento'], 'Respuesta confirmada']],
     color: { accent:'#…', ink:'#…', paper:'#…' },
     api: '/api/chat'                                  // opcional: respuestas con IA; si falla, usa las locales
   };
*/
(function () {
  var C = window.MAREJADA_CHAT; if (!C || document.getElementById('mjc')) return;
  var K = C.color || {}, AC = K.accent || '#1f6f5c', INK = K.ink || '#16181a', PAP = K.paper || '#ffffff';
  var CORTO = C.corto || C.nombre;
  if (!C.horario) {
    var RH = (window.MAREJADA_RESERVAS || {}).horario;
    if (RH) C.horario = RH;
    else {
      var lis = document.querySelectorAll('#hours li[data-d]'), HH = {}, alg = false;
      [].forEach.call(lis, function (li) {
        var t = li.textContent, fr = [], re = /(\d{1,2})[:.](\d{2})\s*(?:–|-|a)\s*(\d{1,2})[:.](\d{2})/g, m;
        while ((m = re.exec(t))) { var a = +m[1] * 60 + +m[2], b = +m[3] * 60 + +m[4]; if (b <= a) b += 1440; fr.push([a, b]); }
        HH[li.getAttribute('data-d')] = fr; if (fr.length) alg = true;
      });
      if (alg) C.horario = HH;
    }
  }
  var T = ({
    restaurante: { cita: 'reservar mesa', verbo: 'reservar', que: '¿Para qué día, a qué hora y cuántos seríais?' },
    cafeteria: { cita: 'hacer un encargo', verbo: 'encargar', que: '¿Qué te apetece encargar y para cuándo?' },
    taller: { cita: 'pedir presupuesto', verbo: 'pedir presupuesto', que: '¿Qué vehículo es y qué le pasa?' },
    veterinaria: { cita: 'pedir cita', verbo: 'pedir cita', que: '¿Cómo se llama tu mascota, qué le pasa y qué día te viene bien?' },
    gimnasio: { cita: 'apuntarte o probar una clase', verbo: 'apuntarte', que: '¿Qué te gustaría hacer y qué días te vienen bien?' },
    canina: { cita: 'pedir cita', verbo: 'pedir cita', que: '¿Cómo se llama tu perro, qué raza es y qué día te viene bien?' },
    fisio: { cita: 'pedir cita', verbo: 'pedir cita', que: '¿Qué te pasa y qué día te viene bien?' },
    hogar: { cita: 'pedir presupuesto', verbo: 'pedir presupuesto', que: '¿Qué trabajo necesitas, en qué municipio y para cuándo?' }
  })[C.tipo] || { cita: 'pedir cita', verbo: 'pedir cita', que: '¿Qué te quieres hacer y qué día te viene bien?' };

  var css = '#mjc-b{position:fixed;right:16px;bottom:88px;z-index:90;display:flex;align-items:center;gap:8px;border:0;cursor:pointer;background:' + INK + ';color:' + PAP + ';font:600 14px/1 system-ui,-apple-system,sans-serif;padding:12px 16px 12px 12px;border-radius:99px;box-shadow:0 10px 30px -8px #0006;transition:transform .3s}' +
    '#mjc-b:hover{transform:translateY(-2px)}#mjc-b i{width:28px;height:28px;border-radius:50%;background:' + AC + ';display:grid;place-items:center;position:relative}' +
    '#mjc-b i:after{content:"";position:absolute;right:-1px;top:-1px;width:9px;height:9px;border-radius:50%;background:#3ad07a;border:2px solid ' + INK + '}' +
    '#mjc{position:fixed;right:16px;bottom:88px;z-index:91;width:min(380px,calc(100vw - 24px));height:min(560px,calc(100svh - 120px));display:flex;flex-direction:column;background:' + PAP + ';color:' + INK + ';border-radius:22px;overflow:hidden;box-shadow:0 24px 60px -12px #0007;font:400 15px/1.45 system-ui,-apple-system,sans-serif;transform:translateY(16px) scale(.98);opacity:0;visibility:hidden;transition:opacity .3s,transform .3s,visibility .3s}' +
    '#mjc.on{opacity:1;transform:none;visibility:visible}' +
    '#mjc header{display:flex;align-items:center;gap:10px;padding:14px 14px 12px;background:' + INK + ';color:' + PAP + '}' +
    '#mjc header b{display:block;font-size:15px}#mjc header small{opacity:.75;font-size:12px}#mjc header small:before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#3ad07a;margin-right:6px}' +
    '#mjc header .av{width:36px;height:36px;border-radius:50%;background:' + AC + ';display:grid;place-items:center;font-weight:700;flex:0 0 36px}' +
    '#mjc header button{margin-left:auto;background:transparent;border:0;color:inherit;font-size:22px;cursor:pointer;width:36px;height:36px}' +
    '#mjc .log{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:8px;background:' + PAP + '}' +
    '#mjc .m{max-width:84%;padding:9px 13px;border-radius:16px;white-space:pre-line;animation:mjcin .3s ease}' +
    '#mjc .m.b{background:#0000000d;border-bottom-left-radius:5px;align-self:flex-start}' +
    '#mjc .m.u{background:' + AC + ';color:#fff;border-bottom-right-radius:5px;align-self:flex-end}' +
    '#mjc .m a.go{display:inline-block;margin-top:8px;padding:8px 12px;border-radius:99px;background:' + INK + ';color:' + PAP + ';text-decoration:none;font-weight:600;font-size:14px}' +
    '#mjc .dots{display:flex;gap:4px;padding:12px 14px}#mjc .dots span{width:6px;height:6px;border-radius:50%;background:#0006;animation:mjcd 1s infinite}#mjc .dots span:nth-child(2){animation-delay:.15s}#mjc .dots span:nth-child(3){animation-delay:.3s}' +
    '#mjc .chips{display:flex;gap:6px;overflow-x:auto;padding:0 12px 10px;scrollbar-width:none}#mjc .chips::-webkit-scrollbar{display:none}' +
    '#mjc .chips button{flex:0 0 auto;border:1px solid #00000022;background:transparent;color:inherit;border-radius:99px;padding:7px 12px;font:500 13px system-ui,sans-serif;cursor:pointer}' +
    '#mjc form{display:flex;gap:8px;padding:10px 12px 12px;border-top:1px solid #00000012}' +
    '#mjc input{flex:1;min-width:0;border:1px solid #00000022;border-radius:99px;padding:11px 14px;font:16px system-ui,sans-serif;background:#fff;color:#111}' +
    '#mjc form button{border:0;border-radius:50%;width:42px;height:42px;background:' + AC + ';color:#fff;font-size:18px;cursor:pointer}' +
    '#mjc .m.b.op{max-width:94%}#mjc .ops{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}#mjc .ops.h{display:grid;grid-template-columns:repeat(4,1fr)}' +
    '#mjc .ops button{border:1px solid ' + AC + ';background:#fff;color:' + INK + ';border-radius:12px;padding:9px 10px;font:500 14px/1.1 system-ui,sans-serif;cursor:pointer;text-align:center}#mjc .ops button:hover{background:' + AC + ';color:#fff}' +
    '#mjc .ops.done button{opacity:.4;pointer-events:none}#mjc .ops.done button.sel{opacity:1;background:' + AC + ';color:#fff}#mjc .ops small{display:block;font-size:11px;opacity:.7;margin-top:2px}' +
    '#mjc .legal{font-size:11px;opacity:.55;text-align:center;padding:0 12px 8px}' +
    '@keyframes mjcin{from{opacity:0;transform:translateY(6px)}}@keyframes mjcd{50%{opacity:.25}}' +
    '@media(min-width:860px){#mjc-b,#mjc{bottom:24px;right:24px}}' +
    '@media(prefers-reduced-motion:reduce){#mjc,#mjc .m,#mjc-b{transition:none;animation:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var btn = document.createElement('button'); btn.id = 'mjc-b'; btn.type = 'button'; btn.setAttribute('aria-label', 'Abrir chat');
  btn.innerHTML = '<i aria-hidden="true"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg></i>¿Te ayudo?';
  var box = document.createElement('div'); box.id = 'mjc'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Chat de ' + C.nombre);
  box.innerHTML = '<header><span class="av" aria-hidden="true">' + C.nombre.trim().charAt(0) + '</span><div><b>' + C.nombre + '</b><small>Responde al momento</small></div><button type="button" aria-label="Cerrar">×</button></header>' +
    '<div class="log" aria-live="polite"></div><div class="chips"></div>' +
    '<form><input type="text" placeholder="Escribe tu pregunta…" aria-label="Tu mensaje" autocomplete="off"><button type="submit" aria-label="Enviar">➤</button></form>' +
    '<div class="legal">Asistente automático de ' + C.nombre + '. Lo que no sepa, te lo pasa con el negocio.</div>';
  document.body.appendChild(btn); document.body.appendChild(box);
  var log = box.querySelector('.log'), chips = box.querySelector('.chips'), inp = box.querySelector('input');

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) { return String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function has(q, w) { return w.some(function (x) { return q.indexOf(x) > -1; }); }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function waLink(txt) { return C.wa ? 'https://wa.me/' + C.wa + '?text=' + encodeURIComponent(txt) : null; }
  function go(href, label) { return href ? '<a class="go" href="' + esc(href) + '" target="_blank" rel="noopener">' + label + '</a>' : ''; }
  function contacto(txt) {
    if (C.wa) return go(waLink(txt), 'Escribir por WhatsApp');
    if (C.tel) return go('tel:+34' + C.tel.replace(/\D/g, '').replace(/^34/, ''), 'Llamar al ' + C.tel);
    if (C.booksy) return go(C.booksy, 'Abrir Booksy');
    if (C.ig) return go(C.ig, 'Escribir por Instagram');
    if (C.form) return '<a class="go" href="' + esc(C.form) + '">' + (C.formTxt || 'Escribirnos') + '</a>';
    return '';
  }

  function add(html, who) { var d = document.createElement('div'); d.className = 'm ' + who; d.innerHTML = html; log.appendChild(d); log.scrollTop = log.scrollHeight; }
  function say(html, list, hora) {
    var t = document.createElement('div'); t.className = 'm b dots'; t.innerHTML = '<span></span><span></span><span></span>'; log.appendChild(t); log.scrollTop = log.scrollHeight;
    var plain = html.replace(/<[^>]+>/g, '');
    pend = list || null;
    setTimeout(function () {
      t.remove();
      if (!list) return add(html, 'b');
      add(html + '<div class="ops' + (hora ? ' h' : '') + '">' + list.map(function (o, i) { return '<button type="button" data-op="' + i + '">' + o[0] + '</button>'; }).join('') + '</div>', 'b op');
    }, Math.min(1600, 400 + plain.length * 10));
  }
  var pend = null;
  log.addEventListener('click', function (e) {
    var b = e.target.closest('[data-op]'); if (!b) return;
    var g = b.parentNode; if (g.classList.contains('done') || !pend || g !== log.querySelector('.ops:not(.done)')) return;
    g.classList.add('done'); b.classList.add('sel');
    var o = pend[+b.dataset.op]; pend = null;
    add(esc(b.textContent), 'u'); o[1]();
  });

  var D = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
  function hm(m) { m = m % 1440; var h = Math.floor(m / 60), mm = m % 60; return h + ':' + (mm < 10 ? '0' : '') + mm; }
  function franja(a) { return a && a.length ? a.map(function (f) { return hm(f[0]) + '–' + hm(f[1]); }).join(' y ') : 'cerrado'; }
  function ahora() {
    var d = new Date(new Date().toLocaleString('en-US', { timeZone: 'Europe/Madrid' }));
    return { dia: d.getDay(), min: d.getHours() * 60 + d.getMinutes() };
  }
  function horarioTxt() {
    var H = C.horario; if (!H) return null;
    if (typeof H === 'string') return H;
    var n = ahora(), hoy = H[n.dia] || [], abierto = hoy.some(function (f) { return n.min >= f[0] && n.min < f[1]; });
        // agrupa días iguales seguidos
    var out = [], prev = null, ini = null, dias = [1, 2, 3, 4, 5, 6, 0];
    dias.forEach(function (d, i) {
      var f = franja(H[d]);
      if (f !== prev) { if (prev !== null) out.push([ini, dias[i - 1], prev]); ini = d; prev = f; }
      if (i === dias.length - 1) out.push([ini, d, f]);
    });
    var txt = out.map(function (o) { var a = D[o[0]], b = D[o[1]]; return (o[0] === o[1] ? cap(a) : cap(a) + ' a ' + b) + ': ' + o[2]; }).join('\n');
    return (abierto ? 'Ahora mismo estamos abiertos 🟢\n' : 'Ahora mismo estamos cerrados.\n') + txt;
  }
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  var conPrecio = (C.servicios || []).filter(function (s) { return s[1]; });
  var VACIAS = ['cuanto', 'cuesta', 'cuestan', 'vale', 'valen', 'precio', 'precios', 'euros', 'tiene', 'teneis', 'quiero', 'quisiera', 'saber', 'para', 'esta', 'estan', 'hola', 'buenas', 'sale', 'salen', 'cobrais'];
  function raiz(w) { return w.replace(/(es|s)$/, ''); }
  function buscar(q) {
    var qs = norm(q).replace(/[^a-z0-9ñ ]/g, ' ').split(/\s+/).filter(function (w) { return w.length > 3 && VACIAS.indexOf(w) < 0; }).map(raiz);
    if (!qs.length) return [];
    var best = 0, res = [];
    conPrecio.forEach(function (x) {
      var ws = norm(x[0]).replace(/[^a-z0-9ñ ]/g, ' ').split(/\s+/).filter(function (w) { return w.length > 2; }).map(raiz);
      var sc = qs.filter(function (w) { return ws.some(function (v) { return v === w || (w.length > 4 && v.indexOf(w) === 0); }); }).length;
      if (sc > best) { best = sc; res = [x]; } else if (sc && sc === best) res.push(x);
    });
    return res;
  }
  function aCarta() { var c = document.getElementById('carta'); return c ? '<a class="go" href="#carta">Ver la carta</a>' : ''; }

  var paso = null;
  /* Cita guiada: servicio → día con hueco → hora libre → mensaje escrito.
     Los huecos salen del horario del negocio (o de una franja habitual si no lo hay)
     y el negocio los confirma por WhatsApp. */
  var R = window.MAREJADA_RESERVAS || {}, cita = {};
  var LIBRE = { restaurante: 1, canina: 1, veterinaria: 1, fisio: 1, peluqueria: 1, barberia: 1, unas: 1, estetica: 1, gimnasio: 1 };
  function durDe(n) {
    var s = (R.servicios || []).filter(function (x) { return norm(x.nombre) === norm(n || ''); })[0];
    return s && s.min ? s.min : (C.tipo === 'restaurante' ? 60 : (R.intervalo || 30));
  }
  function huecos(fr, desde, min) {
    var paso = R.intervalo || 30, out = [];
    fr.forEach(function (f) { for (var t = Math.ceil(f[0] / paso) * paso; t + min <= f[1]; t += paso) if (t >= desde) out.push(t); });
    return out;
  }
  function diasLibres() {
    var H = C.horario && typeof C.horario === 'object' ? C.horario : null, n = ahora(), out = [];
    var base = new Date(new Date().toLocaleString('en-US', { timeZone: 'Europe/Madrid' }));
    for (var k = 0; k < 21 && out.length < 6; k++) {
      var d = new Date(base); d.setDate(base.getDate() + k); var w = d.getDay();
      var fr = H ? (H[w] || []) : (w === 0 ? [] : (w === 6 ? [[600, 840]] : [[600, 840], [1020, 1200]]));
      var hs = huecos(fr, k === 0 ? n.min + 60 : 0, cita.min); if (!hs.length) continue;
      var et = k === 0 ? 'Hoy' : k === 1 ? 'Mañana' : cap(D[w]).slice(0, 3) + ' ' + d.getDate();
      out.push({ sab: w === 6, et: et, txt: k === 0 ? 'hoy' : k === 1 ? 'mañana' : 'el ' + D[w] + ' ' + d.getDate(), hs: hs });
    }
    return out;
  }
  function pideDia() {
    var ds = diasLibres(), H = C.horario && typeof C.horario === 'object';
    if (!ds.length) return say('Ahora mismo no veo huecos en el horario. Escríbele a ' + CORTO + ' y te busca uno:\n' + contacto('¡Hola! Quería ' + T.cita + '. ¿Qué huecos tenéis?'));
    say((H ? 'Estos son los próximos días con hueco:' : '¿Qué día te viene mejor?'),
      ds.map(function (d) { return [d.et, function () { cita.dia = d; pideHora(); }]; }));
  }
  function pideHora() {
    if (!(C.horario && typeof C.horario === 'object')) {
      var fr = cita.dia.sab ? [['Por la mañana', 'por la mañana']] : [['Por la mañana', 'por la mañana'], ['Por la tarde', 'por la tarde']];
      return say('¿Mejor por la mañana o por la tarde? ' + CORTO + ' te dice la hora exacta que tiene libre:',
        fr.map(function (f) { return [f[0], function () { cita.franja = f[1]; C.tipo === 'restaurante' ? pidePax() : cierra(); }]; }));
    }
    var hs = cita.dia.hs, man = hs.filter(function (t) { return t % 1440 < 900; }), tar = hs.filter(function (t) { return t % 1440 >= 900; });
    var lista = hs;
    if (hs.length > 16) lista = hs.filter(function (t, i) { return i % Math.ceil(hs.length / 16) === 0; });
    say('Horas libres para ' + cita.dia.txt + ':',
      lista.map(function (t) { return [hm(t), function () { cita.hora = t; C.tipo === 'restaurante' ? pidePax() : cierra(); }]; }), true);
  }
  function pidePax() {
    say('¿Cuántos seríais?', ['1', '2', '3', '4', '5', '6', 'Más de 6'].map(function (x) { return [x, function () { cita.pax = x; cierra(); }]; }));
  }
  function cierra() {
    var lo = (cita.serv ? ' para ' + cita.serv.toLowerCase() : '') + ' ' + cita.dia.txt + (cita.franja ? ' ' + cita.franja : ' a las ' + hm(cita.hora)) + (cita.pax ? ', para ' + cita.pax + (cita.pax === '1' ? ' persona' : ' personas') : '');
    var txt = '¡Hola! Te escribo desde la web. Quería ' + T.cita + lo + '. ¿Me lo confirmáis?' + (C.tipo === 'canina' ? ' Mi perro se llama: ' : '');
    var fin = C.wa ? go(waLink(txt), 'Enviar por WhatsApp') : contacto('');
    say('¡Perfecto! Quedaría así: ' + T.cita + lo + ' 📅\n' + (C.wa ? 'Dale a enviar y ' + CORTO + ' te confirma el hueco:' : 'Llama y te lo confirman al momento:') + '\n' + fin);
    cita = {};
  }
  function citaInicio() {
    if (C.booksy) return say(pick(['¡Genial! Los huecos libres los ves aquí y reservas en un momento:', '¡Perfecto! Aquí ves los huecos y eliges el que te venga:']) + '\n' + go(C.booksy, 'Ver huecos en Booksy'));
    if ((C.wa || C.tel) && LIBRE[C.tipo || 'peluqueria']) {
      cita = {};
      var sv = (C.servicios || []).map(function (x) { return x[0]; }).slice(0, 8);
      if (sv.length && C.tipo !== 'restaurante') {
        return say(pick(['¡Claro! ', '¡Vamos a ello! ']) + '¿Qué te quieres hacer?', sv.map(function (n) { return [esc(n), function () { cita.serv = n; cita.min = durDe(n); pideDia(); }]; })
          .concat([['Otra cosa', function () { cita.min = durDe(); pideDia(); }]]));
      }
      cita.min = durDe(); return pideDia();
    }
    if (C.wa) { paso = 'cita'; return say(pick(['¡Claro! ', '¡Vamos a ello! ']) + T.que); }
    say('Para ' + T.cita + ' lo más rápido es hablar con ' + CORTO + ':\n' + contacto(''));
  }

  function local(qRaw) {
    var q = norm(qRaw);
    if (paso === 'cita') {
      paso = null;
      var txt = '¡Hola! Te escribo desde la web. Quería ' + T.cita + ': ' + qRaw.trim();
      return say('¡Apuntado! Te dejo el mensaje ya escrito, solo tienes que darle a enviar y ' + CORTO + ' te confirma:\n' + go(waLink(txt), 'Enviar por WhatsApp'));
    }
    var ex = (C.extra || []).filter(function (e) { return has(q, e[0].map(norm)); })[0];
    if (ex) return say(ex[1]);
    if (/^(hola|buenas|hey|ey|buenos dias|buenas tardes|buenas noches)\b/.test(q) && q.length < 20) return say(pick(['¡Hola! 👋 ¿En qué te ayudo?', '¡Buenas! Dime, ¿qué necesitas?']));
    if (/gracias/.test(q) || /^(vale|ok|okey|genial|perfecto|estupendo|guay)[!. ]*$/.test(q)) return say(pick(['¡A ti! 😊', '¡De nada! Aquí estoy si necesitas algo más.']));
    if (has(q, ['adios', 'hasta luego', 'chao', 'nos vemos'])) return say('¡Hasta pronto! 👋');
    if (has(q, ['cita', 'reserv', 'hueco', 'pedir', 'encarg', 'presupuesto', 'mesa', 'disponib', 'libre'])) return citaInicio();
    if (has(q, ['horario', 'hora', 'abierto', 'abris', 'abre', 'cierra', 'cerrado', 'abiertos', 'cuando'])) {
      var h = horarioTxt();
      return say(h ? h : 'El horario no lo tengo confirmado todavía y no quiero decirte algo mal. Pregúntaselo a ' + CORTO + ':\n' + contacto('¡Hola! ¿Qué horario tenéis?'));
    }
    if (has(q, ['donde', 'direccion', 'llegar', 'ubicacion', 'calle', 'sitio', 'mapa', 'aparc'])) {
      if (has(q, ['aparc'])) return say('Sobre el aparcamiento no tengo información confirmada. ' + (C.direccion ? 'La dirección es ' + C.direccion + '.' : '') + '\n' + go(C.maps, 'Abrir en Google Maps'));
      return say(C.direccion ? 'Estamos en ' + C.direccion + ' 📍\n' + go(C.maps, 'Cómo llegar') : 'La dirección exacta te la confirma ' + CORTO + ':\n' + contacto('¡Hola! ¿Me pasáis la dirección?'));
    }
    if (has(q, ['precio', 'cuanto', 'cuesta', 'vale ', 'valen', 'tarifa', 'euros', '€', 'cobr', 'por persona', 'de media'])) {
      var s = buscar(q), MED = C.media ? '\n\n' + C.media : '';
      if (s.length) return say(s.map(function (x) { return '· ' + x[0] + ': ' + x[1]; }).join('\n') + MED + (conPrecio.length > 12 ? '\n\nLa carta completa, con todos los precios:\n' + aCarta() : ''));
      if (conPrecio.length > 12) return say((C.media ? C.media + '\n\n' : '') + 'Dime qué plato o producto y te digo el precio 😊 Por ejemplo: «¿cuánto valen las croquetas?».\n\nO mira la carta completa con todos los precios:\n' + aCarta());
      if (conPrecio.length) return say('Te paso los que tengo:\n' + conPrecio.map(function (x) { return '· ' + x[0] + ': ' + x[1]; }).join('\n') + '\n\nPara otro servicio, pregúntaselo a ' + CORTO + ':\n' + contacto('¡Hola! Quería saber el precio de: ' + qRaw));
      return say('Los precios no los tengo confirmados y prefiero no decirte uno mal. ' + (C.booksy ? 'En Booksy salen todos:\n' + go(C.booksy, 'Ver precios en Booksy') : 'Pregúntaselo a ' + CORTO + ':\n' + contacto('¡Hola! Quería saber el precio de: ' + qRaw)));
    }
    if (has(q, ['servicio', 'que haceis', 'que hacen', 'ofreceis', 'trabajais', 'carta', 'menu', 'teneis'])) {
      if ((C.servicios || []).length > 12) return say('La carta completa, con precios, está aquí:\n' + aCarta() + '\n\nSi buscas algo concreto, dime el nombre y te digo el precio.');
      if ((C.servicios || []).length) return say('Esto es lo que hacemos:\n' + C.servicios.map(function (x) { return '· ' + x[0]; }).join('\n') + '\n\n¿Quieres ' + T.cita + '?');
    }
    if (has(q, ['telefono', 'llamar', 'whatsapp', 'numero', 'contacto', 'instagram'])) {
      return say('Puedes hablar directamente con ' + CORTO + ':' + (C.wa ? '\n' + go(waLink('¡Hola! Te escribo desde la web.'), 'WhatsApp') : '') + (C.tel ? '\n' + go('tel:+34' + C.tel.replace(/\D/g, '').replace(/^34/, ''), 'Llamar') : '') + (C.ig ? '\n' + go(C.ig, 'Instagram') : '') + (!C.wa && !C.tel && C.booksy ? '\n' + go(C.booksy, 'Booksy') : ''));
    }
    // no lo sabe: lo pasa al negocio con la pregunta escrita
    return say(pick(['Eso no lo sé seguro y no quiero decirte algo mal.', 'Uy, eso mejor te lo confirma ' + CORTO + ' directamente.']) + (C.wa ? ' Te dejo tu pregunta ya escrita:\n' : (contacto('') ? ' Puedes preguntárselo aquí:\n' : '')) + contacto('¡Hola! Te escribo desde la web: ' + qRaw));
  }

  var hist = [];
  function enviar(q) {
    q = q.trim(); if (!q) return; if (pend) { pend = null; var og = log.querySelector('.ops:not(.done)'); og && og.classList.add('done'); } add(esc(q), 'u'); hist.push({ role: 'user', content: q });
    if (C.api && paso === null) {
      fetch(C.api, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ messages: hist.slice(-10), negocio: C }) })
        .then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (j) { if (!j || !j.reply) throw 0; hist.push({ role: 'assistant', content: j.reply }); if (/\[RESERVAR\]/.test(j.reply)) { say(esc(j.reply.replace('[RESERVAR]', '').trim())); citaInicio(); } else say(esc(j.reply)); })
        .catch(function () { local(q); });
    } else local(q);
  }

  (C.chips || [['🕐 Horario', 'Horario'], ['💶 Precios', 'Precios'], ['📍 Dónde estáis', 'Dónde estáis'], ['📅 ' + cap(T.cita), cap(T.cita)]]).forEach(function (c) {
    var b = document.createElement('button'); b.type = 'button'; b.textContent = c[0]; b.onclick = function () { enviar(c[1]); }; chips.appendChild(b);
  });
  log.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href^="#"]'); if (a) close(); });
  box.querySelector('form').onsubmit = function (e) { e.preventDefault(); enviar(inp.value); inp.value = ''; };
  var abierto = false, saludado = false;
  function open() { abierto = true; box.classList.add('on'); btn.style.visibility = 'hidden'; if (!saludado) { saludado = true; say(pick(['¡Hola! 👋 Soy el asistente de ' + C.nombre + '. ¿En qué te ayudo?', '¡Buenas! 👋 ¿Qué necesitas? Te respondo al momento.'])); } setTimeout(function () { if (matchMedia('(min-width:860px)').matches) inp.focus(); }, 300); }
  function close() { abierto = false; box.classList.remove('on'); btn.style.visibility = ''; }
  btn.onclick = open; box.querySelector('header button').onclick = close;
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && abierto) close(); });
  window.__mjcOpen = open; window.__mjcSend = enviar;
  if (/[?&]chat=1/.test(location.search)) setTimeout(open, 800);
})();
