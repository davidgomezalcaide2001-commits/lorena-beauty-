(function () {
  'use strict';
  // Número de WhatsApp que recibe los presupuestos (34 + 9 cifras). PENDIENTE.
  var WA = '';

  var d = document, root = d.documentElement;
  root.classList.replace('nojs', 'js');
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- idioma ---------- */
  var lang = 'es';
  $$('[data-en]').forEach(function (e) { e.dataset.es = e.innerHTML; });
  $$('[data-en-ph]').forEach(function (e) { e.dataset.esPh = e.placeholder; });
  function t(es, en) { return lang === 'es' ? es : en; }
  function setLang(l) {
    lang = l; root.lang = l;
    $$('[data-en]').forEach(function (e) { e.innerHTML = l === 'es' ? e.dataset.es : e.dataset.en; });
    $$('[data-en-ph]').forEach(function (e) { e.placeholder = l === 'es' ? e.dataset.esPh : e.dataset.enPh; });
    $$('.lang button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.lang === l); });
    updateWizardLabels(); renderFinder();
  }
  $$('.lang button').forEach(function (b) { b.addEventListener('click', function () { setLang(b.dataset.lang); }); });

  /* ---------- whatsapp ---------- */
  function wa(text) { return 'https://api.whatsapp.com/send?' + (WA ? 'phone=' + WA + '&' : '') + 'text=' + encodeURIComponent(text); }
  function open(text) { window.open(wa(text), '_blank', 'noopener'); }
  $$('[data-wa]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      open(a.dataset.wa === 'pro'
        ? t('Hola! Soy profesional en la provincia de Málaga y me gustaría unirme a Vergel.', 'Hi! I am a professional in Málaga province and would like to join Vergel.')
        : t('Hola! Tengo una pregunta sobre vuestros servicios.', 'Hi! I have a question about your services.'));
    });
  });

  /* ---------- cabecera, menú y barra móvil ---------- */
  var hdr = $('#hdr'), mbar = $('#mbar'), hero = $('.hero');
  addEventListener('scroll', function () { hdr.classList.toggle('scrolled', scrollY > 8); }, { passive: true });
  new IntersectionObserver(function (es) { mbar.classList.toggle('show', !es[0].isIntersecting); }).observe($('#presupuesto'));

  var mm = $('#mm'), mbtn = $('#mm > button');
  function setMega(o) { mm.classList.toggle('open', o); mbtn.setAttribute('aria-expanded', o); }
  mbtn.addEventListener('click', function (e) { e.stopPropagation(); setMega(!mm.classList.contains('open')); });
  if (matchMedia('(hover:hover)').matches) {
    mm.addEventListener('mouseenter', function () { setMega(true); });
    mm.addEventListener('mouseleave', function () { setMega(false); });
  }
  d.addEventListener('click', function (e) { if (!mm.contains(e.target)) setMega(false); });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') { setMega(false); setDrawer(false); } });
  $$('.mega a').forEach(function (a) { a.addEventListener('click', function () { selectTab(a.dataset.tab); setMega(false); }); });

  var burger = $('#burger'), drawer = $('#drawer');
  function setDrawer(o) { drawer.classList.toggle('open', o); burger.setAttribute('aria-expanded', o); }
  burger.addEventListener('click', function () { setDrawer(!drawer.classList.contains('open')); });
  $$('#drawer a').forEach(function (a) { a.addEventListener('click', function () { setDrawer(false); }); });

  /* ---------- pestañas de servicios ---------- */
  function selectTab(id) {
    $$('.tab').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.t === id); });
    $$('.panel').forEach(function (p) { p.classList.toggle('on', p.dataset.p === id); });
  }
  $$('.tab').forEach(function (b, i, all) {
    b.addEventListener('click', function () { selectTab(b.dataset.t); });
    b.addEventListener('keydown', function (e) {
      var k = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (!k) return; e.preventDefault();
      var n = all[(i + k + all.length) % all.length]; n.focus(); selectTab(n.dataset.t);
    });
  });

  /* ---------- municipios ---------- */
  var Z = window.ZONAS || {}, MUNIS = [];
  Object.keys(Z).forEach(function (c) { Z[c].forEach(function (m) { MUNIS.push({ m: m, c: c }); }); });
  var norm = function (s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9 ]/g, ' ').trim(); };
  function search(q) {
    q = norm(q); if (!q) return [];
    var a = [], b = [];
    MUNIS.forEach(function (x) { var n = norm(x.m); if (n.indexOf(q) === 0) a.push(x); else if (n.indexOf(q) > 0) b.push(x); });
    return a.concat(b).slice(0, 8);
  }
  function autocomplete(input, list, onPick) {
    var items = [], idx = -1;
    function close() { list.classList.remove('show'); input.setAttribute('aria-expanded', 'false'); idx = -1; }
    function render() {
      items = search(input.value);
      list.innerHTML = items.map(function (x, i) { return '<li role="option" id="' + list.id + '-' + i + '" aria-selected="false">' + x.m + '<small>' + x.c + '</small></li>'; }).join('');
      var on = items.length > 0; list.classList.toggle('show', on); input.setAttribute('aria-expanded', on); idx = -1;
    }
    function pick(i) { var x = items[i]; if (!x) return; input.value = x.m; close(); onPick && onPick(x); }
    function hi(i) { $$('li', list).forEach(function (li, j) { li.setAttribute('aria-selected', j === i); }); idx = i; if (i >= 0) input.setAttribute('aria-activedescendant', list.id + '-' + i); }
    input.addEventListener('input', function () { render(); onPick && onPick(null); });
    input.addEventListener('keydown', function (e) {
      if (!list.classList.contains('show')) return;
      if (e.key === 'ArrowDown') { e.preventDefault(); hi(Math.min(idx + 1, items.length - 1)); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); hi(Math.max(idx - 1, 0)); }
      else if (e.key === 'Enter') { e.preventDefault(); pick(idx < 0 ? 0 : idx); }
      else if (e.key === 'Escape') close();
    });
    list.addEventListener('mousedown', function (e) { var li = e.target.closest('li'); if (li) { e.preventDefault(); pick($$('li', list).indexOf(li)); } });
    input.addEventListener('blur', function () { setTimeout(close, 120); });
  }

  // muro de municipios + buscador
  var wall = $('#wall'), fres = $('#fres'), found = null;
  wall.innerHTML = MUNIS.map(function (x) { return '<button type="button" title="' + x.c + '">' + x.m + '</button>'; }).join('<i>/</i>');
  var wbtns = $$('button', wall);
  wbtns.forEach(function (b, i) { b.style.transitionDelay = (i * 12) + 'ms'; });
  function startQuote(m) {
    $('#muni').value = m;
    $('#presupuesto').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
  }
  wbtns.forEach(function (b) { b.addEventListener('click', function () { startQuote(b.textContent); }); });
  function renderFinder() {
    if (!fres) return;
    var q = norm($('#fmuni').value);
    wall.classList.toggle('q', !!q);
    wbtns.forEach(function (b) { b.style.transitionDelay = q ? '0ms' : b.style.transitionDelay; b.classList.toggle('hit', !!q && norm(b.textContent).indexOf(q) > -1); });
    if (found) {
      fres.innerHTML = '<div class="yes"><svg class="ico"><use href="#tick"/></svg><span>' + t('Sí, trabajamos en <b>' + found.m + '</b>. ', 'Yes, we work in <b>' + found.m + '</b>. ') + '<a href="#presupuesto" id="fgo">' + t('Pedir presupuesto', 'Get a quote') + '</a></span></div>';
      $('#fgo').addEventListener('click', function (ev) { ev.preventDefault(); startQuote(found.m); });
    } else if (q.length > 2 && !search(q).length) {
      fres.innerHTML = t('No aparece en la lista. Escríbenos igualmente y te decimos si llegamos.', "It's not on the list. Message us anyway and we'll tell you if we can get there.");
    } else fres.innerHTML = '';
  }
  autocomplete($('#fmuni'), $('#facl'), function (x) { found = x; renderFinder(); });
  // unico momento animado: el muro se enciende al llegar a el
  new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { wall.classList.add('lit'); o.disconnect(); } }, { threshold: .3 }).observe(wall);
  if (reduce) wall.classList.add('lit');

  /* ---------- asistente de presupuesto ---------- */
  var form = $('#presupuesto'), steps = $('#steps'), step = 0, N = 4;
  var titles = [['servicio', 'service'], ['propiedad', 'property'], ['zona y fecha', 'area and date'], ['tus datos', 'your details']];
  autocomplete($('#muni'), $('#acl'));
  function updateWizardLabels() {
    $('#wstep').textContent = t('Paso ', 'Step ') + (step + 1) + t(' de ', ' of ') + N + ': ' + titles[step][lang === 'es' ? 0 : 1];
    $('#wnextt').textContent = step === N - 1 ? t('Enviar por WhatsApp', 'Send via WhatsApp') : t('Continuar', 'Continue');
  }
  function go(n) {
    step = n;
    steps.style.transform = 'translateX(' + (-100 * n) + '%)';
    $$('.prog i').forEach(function (p, i) { p.classList.toggle('on', i <= n); });
    $('#wback').classList.toggle('on', n > 0);
    var cur = $$('.st', steps)[n]; if (cur) $('#sview').style.height = cur.offsetHeight + 'px';
    $$('.st', steps).forEach(function (s, i) { s.inert = i !== n; });
    $('#werr').textContent = '';
    updateWizardLabels();
  }
  function val(name) { var e = form.querySelector('[name=' + name + ']:checked') || form.elements[name]; return e ? e.value : ''; }
  function part(v) { return (v || '').split('|')[lang === 'es' ? 0 : 1] || v; }
  function validate() {
    if (step === 0 && !$$('[name=s]:checked', form).length) return t('Elige al menos un servicio.', 'Pick at least one service.');
    if (step === 2 && !$('#muni').value.trim()) return t('Dinos el municipio.', 'Tell us the town.');
    if (step === 3 && !$('#nombre').value.trim()) return t('Dinos tu nombre.', 'Tell us your name.');
    return '';
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var err = validate(); if (err) { $('#werr').textContent = err; return; }
    if (step < N - 1) return go(step + 1);
    var s = $$('[name=s]:checked', form).map(function (c) { return part(c.value); }).join(', ');
    var L = lang === 'es'
      ? ['Hola! Quería pedir presupuesto.', 'Servicio', 'Propiedad', 'Tamaño', 'Municipio', 'Frecuencia', 'Para cuándo', 'Soy']
      : ['Hi! I would like a quote.', 'Service', 'Property', 'Size', 'Town', 'Frequency', 'When', 'My name is'];
    var msg = L[0] + '\n' + L[1] + ': ' + s + '\n' + L[2] + ': ' + part(val('tipo')) + '\n' + L[3] + ': ' + part(val('tam')) +
      '\n' + L[4] + ': ' + $('#muni').value.trim() + '\n' + L[5] + ': ' + part(val('freq')) + '\n' + L[6] + ': ' + part($('#cuando').value) +
      ($('#msg').value.trim() ? '\n' + $('#msg').value.trim() : '') + '\n' + L[7] + ' ' + $('#nombre').value.trim();
    if (window.VergelEnviar) window.VergelEnviar(msg, wa(msg), lang); else open(msg);
  });
  $('#wback').addEventListener('click', function () { if (step > 0) go(step - 1); });
  // botones que preseleccionan servicio o plan
  $$('[data-svc],[data-plan]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (a.dataset.svc) $$('[name=s]', form).forEach(function (c) { c.checked = c.value.split('|')[0] === a.dataset.svc; });
      if (a.dataset.plan) {
        $('[name=s][value^="Mantenimiento"]', form).checked = true;
        var f = /semanal/.test(a.dataset.plan) ? 'Cada semana' : /15/.test(a.dataset.plan) ? 'Cada 15 días' : 'Cada mes';
        $$('[name=freq]', form).forEach(function (r) { r.checked = r.value.indexOf(f) === 0; });
        if (/piscina/.test(a.dataset.plan)) $('[name=s][value^="Piscina"]', form).checked = true;
      }
      go(0);
    });
  });
  go(0);

  /* ---------- antes / después ---------- */
  var sl = $('#slider');
  $('input', sl).addEventListener('input', function () { sl.style.setProperty('--p', this.value + '%'); });

  /* ---------- conversación de ejemplo ---------- */
  var chat = $('#chat'), bubs = $$('.bub', chat), typing = $('#typing'), played = false;
  function play() {
    if (played) return; played = true;
    if (reduce) { bubs.forEach(function (b) { b.classList.add('show'); }); return; }
    var i = 0;
    (function next() {
      if (i >= bubs.length) return;
      var b = bubs[i], them = b.classList.contains('them');
      if (them) { chat.insertBefore(typing, b); typing.classList.add('show'); }
      setTimeout(function () { typing.classList.remove('show'); b.classList.add('show'); i++; setTimeout(next, 650); }, them ? 1300 : 450);
    })();
  }
  new IntersectionObserver(function (es) { if (es[0].isIntersecting) play(); }, { threshold: .35 }).observe(chat);

  /* ---------- entradas al hacer scroll ---------- */
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
  $$('.rv').forEach(function (e) { io.observe(e); });

  $('#yr').textContent = new Date().getFullYear();
  if ((navigator.language || 'es').slice(0, 2) !== 'es') setLang('en');
})();

(function(){function fit(){var v=document.getElementById("sview"),s=document.getElementById("steps");if(!v||!s)return;var i=Math.round(-parseFloat((s.style.transform.match(/-?[\d.]+/)||[0])[0])/100)||0;var c=s.querySelectorAll(".st")[i];if(c)v.style.height=c.offsetHeight+"px";}addEventListener("resize",fit);document.fonts&&document.fonts.ready.then(fit);addEventListener("load",fit);document.addEventListener("click",function(e){if(e.target.closest(".lang"))setTimeout(fit,50);});})();
