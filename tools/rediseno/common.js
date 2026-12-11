(() => {
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const HOR = /*HOR*/null;
  const now = new Date(new Date().toLocaleString('en-US', { timeZone: 'Europe/Madrid' })), d = now.getDay(), m = now.getHours() * 60 + now.getMinutes();
  $$('#hours li[data-d]').forEach(li => li.classList.toggle('today', +li.dataset.d === d));
  if (HOR) {
    const prev = HOR[(d + 6) % 7] || [], late = prev.some(([a, b]) => b > 1440 && m < b - 1440);
    const rs = HOR[d] || [], open = late || rs.some(([a, b]) => m >= a && m < b);
    const hhmm = x => Math.floor((x % 1440) / 60) + ':' + String(x % 60).padStart(2, '0');
    let txt = open ? 'Abierto ahora' : 'Cerrado ahora';
    if (open) { const r = rs.find(([a, b]) => m >= a && m < b) || prev.find(([a, b]) => b > 1440); if (r) txt += ' · cierra a las ' + hhmm(r[1]); }
    else { const nx = rs.find(([a]) => a > m); if (nx) txt += ' · abre a las ' + hhmm(nx[0]); }
    $$('[data-status]').forEach(s => { s.textContent = txt; s.classList.toggle('open', open); });
  } else $$('[data-status]').forEach(s => s.textContent = 'Cita por WhatsApp');
  const nav = document.querySelector('[data-nav]');
  if (nav) { let last = 0; addEventListener('scroll', () => { const y = scrollY; nav.classList.toggle('solid', y > 40); nav.classList.toggle('is-hidden', y > last && y > 600); last = y; }, { passive: true }); }
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  $$('[data-reveal]').forEach(el => { el.style.transitionDelay = (+el.dataset.delay || 0) + 'ms'; io.observe(el); });
  document.documentElement.classList.add('ready');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const par = $$('[data-par]');
  if (par.length) {
    let tick = false;
    const run = () => { par.forEach(el => { const r = el.parentNode.getBoundingClientRect(), k = +el.dataset.par || .08, lim = r.height * .06; const y = Math.max(-lim, Math.min(lim, (r.top + r.height / 2 - innerHeight / 2) * -k)); el.style.transform = `translate3d(0,${y}px,0) scale(1.14)`; }); tick = false; };
    addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(run); } }, { passive: true }); run();
  }
})();
