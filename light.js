// A red studio light behind the black pages. It follows the mouse, drifts on
// touch screens, and stays still for anyone who prefers reduced motion.
// Only transforms change, so the browser never has to redraw the page.
(() => {
  const light = document.createElement('div'), grain = document.createElement('div');
  light.className = 'light'; grain.className = 'grain';
  light.setAttribute('aria-hidden', 'true');
  light.append(grain); document.body.append(light);

  const DOT = 6;   // must match the .grain pattern in style.css
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  let x = innerWidth * 0.72, y = innerHeight * 0.3, goalX = x, goalY = y, frame = 0, drifting = false;

  const place = () => {
    light.style.transform = `translate(${x}px, ${y}px)`;
    grain.style.transform = `translate(${-(x % DOT)}px, ${-(y % DOT)}px)`;   // the texture stays put
  };
  const tick = now => {
    frame = 0;
    if (drifting) {
      goalX = innerWidth * (0.5 + 0.4 * Math.sin(now / 5200));
      goalY = innerHeight * (0.42 + 0.3 * Math.sin(now / 7900));
    }
    x += (goalX - x) * 0.1; y += (goalY - y) * 0.1;
    place();
    if (!still.matches && (drifting || Math.abs(goalX - x) + Math.abs(goalY - y) > 0.5)) frame = requestAnimationFrame(tick);
  };
  const go = () => { if (!frame && !still.matches) frame = requestAnimationFrame(tick); };

  addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse') return;
    drifting = false; goalX = e.clientX; goalY = e.clientY; go();
  }, { passive: true });
  place();
  if (matchMedia('(hover: none)').matches) { drifting = true; go(); }
})();
