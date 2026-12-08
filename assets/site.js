/* Shared behaviour: mobile menu, floating WhatsApp button, lead click event,
   and the optional price estimator. Edit in lead-sites/engine/. */
(() => {
  const root = document.documentElement;

  // mobile menu
  const btn = document.querySelector('[data-menu-btn]');
  const menu = document.getElementById('menu');
  if (btn && menu) {
    const behind = () => [document.querySelector('main'), document.querySelector('.site-footer'), document.querySelector('.fab'), document.querySelector('.skip')].filter(Boolean);
    const set = (open, focusMenu) => {
      btn.setAttribute('aria-expanded', String(open));
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      root.toggleAttribute('data-menu-open', open);
      behind().forEach((el) => { el.inert = open; });
      if (open && focusMenu) { const first = menu.querySelector('a'); if (first) first.focus(); }
    };
    btn.addEventListener('click', () => set(btn.getAttribute('aria-expanded') !== 'true', true));
    menu.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') { set(false); btn.focus(); }
    });
    matchMedia('(min-width: 861px)').addEventListener('change', (m) => { if (m.matches) set(false); });
  }

  // floating WhatsApp button: show once the hero (with its own WhatsApp button) is out of view
  const fab = document.querySelector('.fab');
  const hero = document.querySelector('[data-hero]');
  if (fab) {
    if (hero && 'IntersectionObserver' in window) {
      new IntersectionObserver(([e]) => fab.toggleAttribute('data-show', !e.isIntersecting), { rootMargin: '0px 0px -40% 0px' }).observe(hero);
    } else {
      fab.setAttribute('data-show', '');
    }
  }

  // count WhatsApp taps as leads in GA4 when it is installed
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="https://wa.me/"]');
    if (a && typeof window.gtag === 'function') {
      window.gtag('event', 'generate_lead', { method: 'whatsapp', link_text: (a.textContent || '').trim().slice(0, 60), page_path: location.pathname });
    }
  });

  // price estimator: unit stepper x service, rewrites the WhatsApp message
  document.querySelectorAll('[data-calc]').forEach((calc) => {
    const brand = calc.dataset.brand;
    const out = calc.querySelector('[data-calc-out]');
    const label = calc.querySelector('[data-calc-label]');
    const count = calc.querySelector('[data-calc-count]');
    const link = calc.querySelector('[data-calc-link]');
    const minus = calc.querySelector('[data-calc-minus]');
    const plus = calc.querySelector('[data-calc-plus]');
    const services = [...calc.querySelectorAll('[data-service]')];
    const max = 6;
    let units = Number(calc.dataset.units || 2);
    let svc = services.find((s) => s.getAttribute('aria-pressed') === 'true') || services[0];
    const money = (n) => 'S$' + n.toLocaleString('en-SG');
    const update = () => {
      const lo = Number(svc.dataset.min) * units;
      const hi = Number(svc.dataset.max) * units;
      const unitsText = units >= max ? `${max} or more units` : `${units} unit${units > 1 ? 's' : ''}`;
      count.textContent = units >= max ? `${max}+` : String(units);
      out.textContent = `${money(lo)} to ${money(hi)}${units >= max ? '+' : ''}`;
      label.textContent = `${svc.dataset.service}, ${unitsText}`;
      const had = document.activeElement;
      minus.disabled = units <= 1;
      plus.disabled = units >= max;
      if (had === plus && plus.disabled) minus.focus();
      if (had === minus && minus.disabled) plus.focus();
      services.forEach((s) => s.setAttribute('aria-pressed', String(s === svc)));
      const u = new URL(link.href);
      u.searchParams.set('text', `Hi ${brand}, I'd like a quote for ${svc.dataset.service.toLowerCase()}, ${unitsText}. My area is: `);
      link.href = u.toString();
      out.classList.remove('is-tick'); void out.offsetWidth; out.classList.add('is-tick');
    };
    minus.addEventListener('click', () => { if (units > 1) { units--; update(); } });
    plus.addEventListener('click', () => { if (units < max) { units++; update(); } });
    services.forEach((s) => s.addEventListener('click', () => { svc = s; update(); }));
    calc.classList.add('is-live');
    update();
    out.classList.remove('is-tick');
  });
})();
