/* El bar de Lorena · motion (GSAP 3.12.5 + ScrollTrigger + Lenis). Todo se ve sin JS y con reduced-motion. */
(() => {
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const madrid = new Date(new Date().toLocaleString('en-US', { timeZone: 'Europe/Madrid' }));
  const day = madrid.getDay(), min = madrid.getHours() * 60 + madrid.getMinutes();
  const H = { 2: [480, 1320], 3: [480, 1320], 4: [480, 1320], 5: [480, 1500], 6: [540, 1500], 0: [540, 1080] };
  const hoy = H[day], ayer = H[(day + 6) % 7];
  const abierto = (hoy && min >= hoy[0] && min < hoy[1]) || (ayer && ayer[1] > 1440 && min < ayer[1] - 1440);
  const momento = min >= 300 && min < 750 ? 'manana' : min >= 750 && min < 1170 ? 'mediodia' : 'noche';

  /* ---------- Carta: pestañas (funciona siempre, con o sin GSAP) ---------- */
  const tabs = $$('.tabs [role=tab]');
  const sel = (b, focus) => {
    tabs.forEach(t => { const on = t === b; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; $('#' + t.getAttribute('aria-controls')).hidden = !on; });
    if (focus) b.focus();
    if (window.ScrollTrigger) ScrollTrigger.refresh();
  };
  tabs.forEach((b, i) => {
    b.addEventListener('click', () => sel(b));
    b.addEventListener('keydown', e => {
      const j = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1 }[e.key];
      if (j === undefined) return; e.preventDefault(); sel(tabs[(j + tabs.length) % tabs.length], true);
    });
  });
  const cur = $('.tabs [data-m="' + momento + '"]');
  if (cur && abierto) { const s = document.createElement('span'); s.className = 'ahora'; s.textContent = 'Ahora'; $('.tn', cur).appendChild(s); sel(cur); }
  $$('[data-open-tab]').forEach(a => a.addEventListener('click', () => { const t = $('.tabs [data-m="' + a.dataset.openTab + '"]'); if (t) sel(t); }));


  /* ---------- Menú móvil a pantalla completa ---------- */
  const burger = $('.burger'), menu = $('#menu'), nav = $('[data-nav]');
  if (burger && menu) {
    const set = on => {
      burger.setAttribute('aria-expanded', on); burger.setAttribute('aria-label', on ? 'Cerrar menú' : 'Abrir menú');
      menu.classList.toggle('open', on); menu.setAttribute('aria-hidden', !on); nav.classList.toggle('menu-on', on);
      document.documentElement.style.overflow = on ? 'hidden' : '';
      if (on) $('a', menu).focus({ preventScroll: true });
    };
    burger.addEventListener('click', () => set(burger.getAttribute('aria-expanded') !== 'true'));
    $$('a', menu).forEach(a => a.addEventListener('click', () => set(false)));
    addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('open')) { set(false); burger.focus(); } });
  }

  /* ---------- Botones: texto que rueda y flecha en su círculo ---------- */
  $$('.btn').forEach(b => {
    const tn = [...b.childNodes].find(n => n.nodeType === 3 && n.textContent.trim()); if (!tn) return;
    const txt = tn.textContent.trim(); b.setAttribute('aria-label', txt);
    const r = document.createElement('span'); r.className = 'roll'; r.setAttribute('aria-hidden', 'true');
    const s = document.createElement('span'); s.dataset.t = txt; s.textContent = txt; r.append(s); tn.replaceWith(r);
    if (b.hasAttribute('data-arrow')) { const a = document.createElement('span'); a.className = 'ar'; a.setAttribute('aria-hidden', 'true'); a.innerHTML = '<svg viewBox="0 0 16 16"><path d="M4 12 12 4M5 4h7v7"/></svg>'; b.append(a); }
  });

  if (!window.gsap || !window.ScrollTrigger) { $('[data-preloader]')?.remove(); return; }
  gsap.registerPlugin(ScrollTrigger);

  /* ---------- Scroll suave (solo escritorio) ---------- */
  let lenis = null;
  if (!reduce && fine && window.Lenis) {
    lenis = new Lenis({ lerp: 0.085, smoothWheel: true, wheelMultiplier: 0.9 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
      const id = a.getAttribute('href'); if (id.length < 2) return; const t = $(id); if (!t) return;
      e.preventDefault(); lenis.scrollTo(t, { offset: id === '#carta' ? 0 : -10, duration: 1.4 });
    }));
  }
  addEventListener('load', () => ScrollTrigger.refresh());
  document.fonts && document.fonts.ready.then(() => ScrollTrigger.refresh());

  /* ---------- Utilidades ---------- */
  const split = el => {
    if (el.dataset.done) return []; el.dataset.done = 1;
    const out = [];
    const walk = node => [...node.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(p => {
          if (!p) return; if (!p.trim()) { frag.append(p); return; }
          const m = document.createElement('span'); m.className = 'w-mask';
          const w = document.createElement('span'); w.className = 'w'; w.textContent = p; m.append(w); frag.append(m); out.push(w);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1) walk(n);
    });
    el.setAttribute('aria-label', el.textContent.trim()); walk(el);
    $$('.w-mask', el).forEach(m => m.setAttribute('aria-hidden', 'true'));
    return out;
  };

  /* ---------- Preloader + entrada del hero ---------- */
  const heroIntro = () => {
    if (reduce) return;
    const words = split($('[data-hero-title]'));
    const tl = gsap.timeline();
    tl.fromTo('[data-hero-img]', { scale: 1.16 }, { scale: 1, duration: 2.4, ease: 'power3.out' }, 0)
      .fromTo(words, { yPercent: 112, filter: 'blur(8px)' }, { yPercent: 0, filter: 'blur(0px)', duration: 1.05, ease: 'power4.out', stagger: 0.06 }, 0.15)
      .fromTo('[data-hero-fade]', { autoAlpha: 0, y: 26 }, { autoAlpha: 1, y: 0, duration: 0.9, ease: 'power3.out', stagger: 0.12 }, 0.55)
      .fromTo('.hero .frame', { clipPath: 'inset(100% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.4, ease: 'power4.inOut' }, 0.1)
      .fromTo('[data-hero-frame]', { scale: 1.3 }, { scale: 1, duration: 2, ease: 'power3.out' }, 0.1)
      .fromTo('.nav .in', { autoAlpha: 0, y: -14 }, { autoAlpha: 1, y: 0, duration: 0.8, ease: 'power3.out' }, 0.5);
  };
  const pre = $('[data-preloader]');
  if (!pre || reduce) { pre?.remove(); heroIntro(); }
  else {
    lenis?.stop();
    let ended = false;
    const done = () => { if (ended) return; ended = true; pre.remove(); lenis?.start(); };
    const cnt = $('[data-cnt]'), fr = $$('.pre .frame img'), c = { v: 0 };
    gsap.timeline()
      .fromTo('[data-preloader-bar]', { scaleX: 0 }, { scaleX: 1, duration: 1.5, ease: 'power3.inOut' })
      .to(c, { v: 100, duration: 1.5, ease: 'power3.inOut', onUpdate: () => { cnt.textContent = Math.round(c.v); } }, 0)
      .add(() => {}, 0);
    fr.forEach((im, i) => { if (i) gsap.fromTo(im, { autoAlpha: 0, scale: 1.15 }, { autoAlpha: 1, scale: 1, duration: 0.35, ease: 'power2.out', delay: 0.28 * i }); });
    gsap.timeline({ delay: 1.55, onComplete: done })
      .to('.pre .frame', { scale: 1.08, autoAlpha: 0, duration: 0.5, ease: 'power3.in' })
      .to('.pre .cnt', { yPercent: 40, autoAlpha: 0, duration: 0.4, ease: 'power3.in' }, 0)
      .to('.pre b, .pre small', { yPercent: -40, autoAlpha: 0, duration: 0.5, ease: 'power3.in', stagger: 0.05 }, '+=.05')
      .to(pre, { yPercent: -100, duration: 0.9, ease: 'power4.inOut' }, '-=.15')
      .add(heroIntro, '-=.55');
    setTimeout(() => { if (!ended) { done(); heroIntro(); } }, 4200);
  }
  if (reduce) return;

  /* Parallax del hero al salir */
  gsap.to('.hero .frame', { yPercent: -8, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  gsap.to('.hero .bg', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  gsap.to('.hero .in', { yPercent: -14, autoAlpha: 0.2, ease: 'none', scrollTrigger: { trigger: '.hero', start: '40% top', end: 'bottom top', scrub: true } });

  /* Titulares por máscara palabra a palabra */
  $$('[data-split]').forEach(el => {
    const w = split(el);
    gsap.fromTo(w, { yPercent: 112, filter: 'blur(8px)' }, { yPercent: 0, filter: 'blur(0px)', duration: 0.95, ease: 'power4.out', stagger: 0.05, scrollTrigger: { trigger: el, start: 'top 84%', once: true } });
  });

  /* Texto grande que se "enciende" palabra a palabra con el scroll */
  $$('[data-scrub-words]').forEach(el => {
    const w = split(el); w.forEach(x => x.classList.add('sw'));
    gsap.to(w, { opacity: 1, stagger: 0.1, ease: 'none', scrollTrigger: { trigger: el, start: 'top 80%', end: 'bottom 45%', scrub: 0.8 } });
  });

  /* Entradas suaves */
  ScrollTrigger.batch('[data-fade]', { start: 'top 86%', once: true, onEnter: b => gsap.fromTo(b, { autoAlpha: 0, y: 34 }, { autoAlpha: 1, y: 0, duration: 0.95, ease: 'power3.out', stagger: 0.1 }) });

  /* Fotos que se abren (clip-path) + parallax interior */
  $$('[data-clip]').forEach(f => {
    gsap.fromTo(f, { clipPath: 'inset(16% 12% 16% 12%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.3, ease: 'power4.out', scrollTrigger: { trigger: f, start: 'top 85%', once: true } });
  });
  $$('.pi').forEach(img => {
    gsap.fromTo(img, { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: img.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  /* Cifras que cuentan */
  $$('[data-count]').forEach(el => {
    const to = +el.dataset.count, dec = +el.dataset.dec || 0, o = { v: 0 };
    gsap.to(o, { v: to, duration: 1.6, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 85%', once: true }, onUpdate: () => { el.textContent = o.v.toFixed(dec).replace('.', ','); } });
  });

  /* ---------- Momento wow: un día en el bar (escena fijada, escritorio) ---------- */
  const mm = gsap.matchMedia();
  mm.add('(min-width: 901px)', () => {
    const dia = $('.dia'), clock = $('[data-clock]'), arc = $('#arc'), done = $('#arcdone'), sun = $('#sun');
    const L = arc.getTotalLength(); done.style.strokeDasharray = L;
    const mos = $$('.mo'), shots = $$('[data-shot]');
    dia.classList.add('pinned');
    gsap.set(mos.slice(1), { autoAlpha: 0, y: 40 });
    gsap.set(shots.slice(1), { clipPath: 'inset(100% 0% 0% 0%)' });
    gsap.set(shots.map(s => $('img', s)), { scale: 1.12 });
    const T = [480, 840, 1290]; // 8:00, 14:00, 21:30
    const st = { t: 0 };
    const paint = () => {
      const k = st.t, mins = k < 0.5 ? T[0] + (T[1] - T[0]) * (k / 0.5) : T[1] + (T[2] - T[1]) * ((k - 0.5) / 0.5);
      const hh = Math.floor(mins / 60), mmn = Math.floor(mins % 60 / 15) * 15;
      clock.textContent = String(hh).padStart(2, '0') + ':' + String(mmn).padStart(2, '0');
      const a = (mins - 480) / (1500 - 480), p = arc.getPointAtLength(L * a);
      sun.setAttribute('cx', p.x); sun.setAttribute('cy', p.y); done.style.strokeDashoffset = L * (1 - a);
      dia.dataset.m = k < 0.33 ? 0 : k < 0.72 ? 1 : 2;
    };
    const tl = gsap.timeline({ scrollTrigger: { trigger: dia, start: 'top top', end: '+=260%', pin: true, scrub: 1.1, anticipatePin: 1, invalidateOnRefresh: true } });
    tl.to(st, { t: 1, duration: 3, ease: 'none', onUpdate: paint }, 0)
      .to($('img', shots[0]), { scale: 1, duration: 1, ease: 'none' }, 0)
      .to(mos[0], { autoAlpha: 0, y: -40, duration: 0.3 }, 0.85)
      .to(shots[1], { clipPath: 'inset(0% 0% 0% 0%)', duration: 0.6, ease: 'power2.inOut' }, 0.75)
      .to($('img', shots[1]), { scale: 1, duration: 1.2, ease: 'none' }, 0.75)
      .to(mos[1], { autoAlpha: 1, y: 0, duration: 0.35 }, 1.05)
      .to(mos[1], { autoAlpha: 0, y: -40, duration: 0.3 }, 2)
      .to(shots[2], { clipPath: 'inset(0% 0% 0% 0%)', duration: 0.6, ease: 'power2.inOut' }, 1.9)
      .to($('img', shots[2]), { scale: 1, duration: 1.1, ease: 'none' }, 1.9)
      .to(mos[2], { autoAlpha: 1, y: 0, duration: 0.35 }, 2.2);
    paint();
    return () => { dia.classList.remove('pinned'); gsap.set([mos, shots, shots.map(s => $('img', s))], { clearProps: 'all' }); };
  });

  /* ---------- Platos apilados ---------- */
  const cards = $$('[data-stack-card]');
  cards.forEach((c, i) => {
    const n = cards[i + 1]; if (!n) return;
    gsap.fromTo(c, { scale: 1, filter: 'brightness(1)', y: 0 }, { scale: 0.9 + i * 0.02, filter: 'brightness(0.6)', y: -20, ease: 'none', scrollTrigger: { trigger: n, start: 'top 85%', end: 'top 20%', scrub: true, invalidateOnRefresh: true } });
  });

  /* ---------- Galería horizontal fijada (escritorio) ---------- */
  mm.add('(min-width: 901px)', () => {
    const track = $('[data-hscroll]'), wrap = track.parentNode;
    const dist = () => Math.max(0, track.scrollWidth - innerWidth);
    const tw = gsap.to(track, { x: () => -dist(), ease: 'none', scrollTrigger: { trigger: wrap, start: 'center center', end: () => '+=' + dist(), pin: '.gal', scrub: 1, anticipatePin: 1, invalidateOnRefresh: true } });
    $$('figure', track).forEach((f, i) => gsap.fromTo($('img', f), { xPercent: -6 }, { xPercent: 6, ease: 'none', scrollTrigger: { trigger: f, containerAnimation: tw, start: 'left right', end: 'right left', scrub: true } }));
  });

  /* ---------- Footer que se revela ---------- */
  gsap.fromTo('[data-end] .in', { yPercent: -18 }, { yPercent: 0, ease: 'none', scrollTrigger: { trigger: '[data-end]', start: 'top bottom', end: 'top 30%', scrub: true } });

  /* ---------- Microinteracciones de escritorio ---------- */
  if (fine) {
    $$('[data-magnetic]').forEach(b => {
      const x = gsap.quickTo(b, 'x', { duration: 0.5, ease: 'power3.out' }), y = gsap.quickTo(b, 'y', { duration: 0.5, ease: 'power3.out' });
      b.addEventListener('mousemove', e => { const r = b.getBoundingClientRect(); x((e.clientX - r.left - r.width / 2) * 0.25); y((e.clientY - r.top - r.height / 2) * 0.35); });
      b.addEventListener('mouseleave', () => { x(0); y(0); });
    });
    // Foto del plato que sigue al cursor en la carta
    const peek = $('.peek'), pimg = $('img', peek);
    const px = gsap.quickTo(peek, 'x', { duration: 0.45, ease: 'power3.out' }), py = gsap.quickTo(peek, 'y', { duration: 0.45, ease: 'power3.out' });
    gsap.set(peek, { xPercent: -50, yPercent: -50, x: innerWidth / 2, y: innerHeight / 2 });
    $$('.rows li[data-img]').forEach(li => {
      li.addEventListener('mouseenter', () => { pimg.src = 'img/' + li.dataset.img + '.webp'; pimg.alt = ''; gsap.to(peek, { autoAlpha: 1, scale: 1, rotate: gsap.utils.random(-5, 5), duration: 0.45, ease: 'power3.out' }); });
      li.addEventListener('mouseleave', () => gsap.to(peek, { autoAlpha: 0, scale: 0.6, duration: 0.35, ease: 'power3.in' }));
    });
    $('.carta').addEventListener('mousemove', e => { px(e.clientX + 150); py(e.clientY); });
  }

  /* ================= Capa wow 2 ================= */
  /* Barra de progreso de lectura */
  gsap.to('.progress', { scaleX: 1, ease: 'none', scrollTrigger: { start: 0, end: 'max', scrub: 0.3 } });

  /* Velocidad del scroll: marquee que acelera y se inclina, galería que se tuerce */
  /* Cinta de platos: fila grande a la izquierda, fila de datos a la derecha; aceleran con el scroll */
  const rows = $$('.mq-row .t').map((t, i) => { t.style.animation = 'none'; return i === 0 ? gsap.to(t, { xPercent: -50, duration: 60, ease: 'none', repeat: -1 }) : gsap.fromTo(t, { xPercent: -50 }, { xPercent: 0, duration: 48, ease: 'none', repeat: -1 }); });
  const its = $$('.mq-a .it'), skewIt = its.length ? gsap.quickTo(its, 'skewX', { duration: 0.6, ease: 'power3.out' }) : null;
  const galFigs = $$('.track figure, .track .q');
  const skewGal = galFigs.length ? gsap.quickTo(galFigs, 'skewX', { duration: 0.6, ease: 'power3.out' }) : null;
  let dir = 1;
  ScrollTrigger.create({ start: 0, end: 'max', onUpdate: self => {
    const v = self.getVelocity(), k = gsap.utils.clamp(-1, 1, v / 2500); dir = self.direction || dir;
    rows.forEach(r => { gsap.to(r, { timeScale: dir * (1 + Math.abs(k) * 6), duration: 0.25, overwrite: true }); gsap.to(r, { timeScale: dir, duration: 1.4, delay: 0.25, ease: 'power2.out' }); });
    skewIt && skewIt(-k * 12); skewGal && innerWidth > 900 && skewGal(k * 6);
  } });
  ScrollTrigger.addEventListener('scrollEnd', () => { skewIt && skewIt(0); skewGal && skewGal(0); });
  /* Las fotos de la cinta se enderezan y crecen al pasar el ratón; la cinta frena */
  if (fine) $$('.mq-a .pill').forEach((pl, i) => { const rot = i % 2 ? 3 : -4; gsap.set(pl, { rotate: rot }); pl.addEventListener('mouseenter', () => { gsap.to(pl, { scale: 1.35, rotate: 0, duration: 0.6, ease: 'power3.out' }); rows.forEach(r => gsap.to(r, { timeScale: 0.15, duration: 0.6, overwrite: true })); }); pl.addEventListener('mouseleave', () => { gsap.to(pl, { scale: 1, rotate: rot, duration: 0.6, ease: 'power3.out' }); rows.forEach(r => gsap.to(r, { timeScale: dir, duration: 0.8 })); }); });
  /* Entrada: la cinta sube palabra a palabra */
  gsap.fromTo('.mq-a .it, .mq-a .pill', { yPercent: 60, autoAlpha: 0 }, { yPercent: 0, autoAlpha: 1, duration: 1, ease: 'power4.out', stagger: 0.03, scrollTrigger: { trigger: '.mq', start: 'top 92%', once: true } });

  /* La carta entra como una lámina que se ensancha */
  gsap.fromTo('.carta', { clipPath: 'inset(0% 4% 0% 4% round 28px)' }, { clipPath: 'inset(0% 0% 0% 0% round 0px)', ease: 'none', scrollTrigger: { trigger: '.carta', start: 'top bottom', end: 'top 25%', scrub: true } });
  gsap.fromTo('.end', { clipPath: 'inset(0% 4% 0% 4% round 28px 28px 0 0)' }, { clipPath: 'inset(0% 0% 0% 0% round 0px 0px 0 0)', ease: 'none', scrollTrigger: { trigger: '.end', start: 'top bottom', end: 'top 30%', scrub: true } });

  /* Estrellas que se dibujan una a una */
  const stars = $('.score .stars');
  if (stars) { const ch = [...stars.textContent]; stars.innerHTML = ch.map(c => '<span style="display:inline-block">' + c + '</span>').join('');
    gsap.fromTo($$('span', stars), { autoAlpha: 0, scale: 0, rotate: -90 }, { autoAlpha: 1, scale: 1, rotate: 0, duration: 0.6, ease: 'back.out(2)', stagger: 0.09, scrollTrigger: { trigger: stars, start: 'top 85%', once: true } }); }

  /* «Lorena» gigante que se rellena al llegar al final */
  gsap.to('.giant .f', { clipPath: 'inset(0 0% 0 0)', ease: 'none', scrollTrigger: { trigger: '.giant', start: 'top bottom', end: 'bottom bottom', scrub: 0.6 } });
  gsap.fromTo('.giant', { yPercent: 30 }, { yPercent: 0, ease: 'none', scrollTrigger: { trigger: '.giant', start: 'top bottom', end: 'bottom bottom', scrub: true } });

  if (fine) {
    /* Cursor propio con etiqueta sobre las fotos */
    const cur = $('.cur'), lab = $('b', cur);
    const cx = gsap.quickTo(cur, 'x', { duration: 0.35, ease: 'power3.out' }), cy = gsap.quickTo(cur, 'y', { duration: 0.35, ease: 'power3.out' });
    let shown = false;
    addEventListener('mousemove', e => { if (!shown) { shown = true; gsap.set(cur, { x: e.clientX, y: e.clientY }); gsap.to(cur, { opacity: 1, duration: 0.3 }); } cx(e.clientX); cy(e.clientY); });
    document.addEventListener('mouseleave', () => { shown = false; gsap.to(cur, { opacity: 0, duration: 0.3 }); });
    const big = (w, txt) => { lab.textContent = txt || ''; gsap.to(cur, { width: w, height: w, margin: -w / 2 + 'px 0 0 ' + (-w / 2) + 'px', duration: 0.5, ease: 'power3.out' }); gsap.to(lab, { opacity: txt ? 1 : 0, scale: txt ? 1 : 0.6, duration: 0.35 }); };
    $$('[data-cursor]').forEach(el => { el.addEventListener('mouseenter', () => big(86, el.dataset.cursor)); el.addEventListener('mouseleave', () => big(12)); });
    $$('a,button,summary').forEach(el => { if (el.closest('[data-cursor]')) return; el.addEventListener('mouseenter', () => big(40)); el.addEventListener('mouseleave', () => big(12)); });
    $$('.rows li[data-img]').forEach(li => { li.addEventListener('mouseenter', () => gsap.to(cur, { opacity: 0, duration: 0.2 })); li.addEventListener('mouseleave', () => gsap.to(cur, { opacity: 1, duration: 0.2 })); });

    /* Platos: la foto se inclina con el ratón y ondula como un caldo */
    const disp = $('#onda feDisplacementMap'), turb = $('#onda feTurbulence'), on = { s: 0, f: 0.012 };
    const paintOnda = () => { disp.setAttribute('scale', on.s); turb.setAttribute('baseFrequency', on.f + ' ' + (on.f * 1.6)); };
    $$('.plato .ph').forEach(ph => {
      const img = $('img', ph);
      const rx = gsap.quickTo(ph, 'rotationX', { duration: 0.8, ease: 'power3.out' }), ry = gsap.quickTo(ph, 'rotationY', { duration: 0.8, ease: 'power3.out' });
      gsap.set(ph, { transformPerspective: 1000 });
      ph.addEventListener('mousemove', e => { const r = ph.getBoundingClientRect(); ry(((e.clientX - r.left) / r.width - 0.5) * 8); rx(-((e.clientY - r.top) / r.height - 0.5) * 8); });
      ph.addEventListener('mouseenter', () => { img.style.filter = 'url(#onda)'; gsap.fromTo(on, { s: 0, f: 0.02 }, { s: 38, f: 0.008, duration: 0.5, ease: 'power2.out', onUpdate: paintOnda, onComplete: () => gsap.to(on, { s: 0, duration: 1.1, ease: 'power3.out', onUpdate: paintOnda, onComplete: () => { img.style.filter = ''; } }) }); });
      ph.addEventListener('mouseleave', () => { rx(0); ry(0); });
    });
  }
})();
