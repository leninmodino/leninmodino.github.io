// Scroll effects for the site. It does nothing unless the head script set .fx,
// which it only does for people who haven't asked their device for reduced motion.
(() => {
  const root = document.documentElement;
  if (!root.classList.contains('fx')) return;

  // Tiles, and the rows of deploy chips, come in as they reach the screen.
  const rows = document.querySelectorAll('[data-run]');
  rows.forEach(row => [...row.children].forEach((c, i) => { c.style.transitionDelay = `${i * 110}ms`; }));
  const seen = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('in');
    seen.unobserve(e.target);
  }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('main article, [aria-label="Pages"] > a').forEach(el => seen.observe(el));
  rows.forEach(el => seen.observe(el));

  // Parallax: each shape moves at its own speed, measured from where its graphic
  // rests (where it sits on load if it's in view, otherwise the middle of the screen).
  const movers = [...document.querySelectorAll('[data-parallax], [data-parallax-x]')].map(el => ({
    el, svg: el.closest('svg'), y: Number(el.dataset.parallax) || 0, x: Number(el.dataset.parallaxX) || 0
  }));
  // The name on the home page stretches as you scroll: "from to" in per cent.
  const stretchy = [...document.querySelectorAll('[data-stretch]')].map(el => {
    const [from, to] = el.dataset.stretch.split(' ').map(Number);
    return { el, from, to };
  });
  let places = new Map();
  const measure = () => {
    places = new Map();
    for (const { svg } of movers) {
      if (places.has(svg)) continue;
      const box = svg.getBoundingClientRect(), top = box.top + scrollY;
      places.set(svg, { top, rest: Math.min(top, (innerHeight - box.height) / 2) });
    }
  };
  let waiting = false;
  const draw = () => {
    waiting = false;
    const y = scrollY;
    for (const m of movers) {
      const p = places.get(m.svg), d = p.top - y - p.rest;
      m.el.style.transform = `translate(${(-d * m.x).toFixed(1)}px, ${(-d * m.y).toFixed(1)}px)`;
    }
    const room = Math.max(1, Math.min(innerHeight * 0.5, root.scrollHeight - innerHeight));
    const t = Math.min(1, y / room);
    for (const s of stretchy) s.el.style.fontStretch = `${(s.from + (s.to - s.from) * t).toFixed(1)}%`;
  };
  const ask = () => { if (!waiting) { waiting = true; requestAnimationFrame(draw); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', () => { measure(); ask(); });
  document.fonts.ready.then(() => { measure(); ask(); });
  measure(); draw();
})();
