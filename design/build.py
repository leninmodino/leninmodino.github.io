"""Build the site from the Design-canvas pages.

Run from anywhere: python design/build.py
It reads design/pages/*.dc.html (copies of the canvas boards) and writes the
pages, style.css and effects.js into the repo root, which GitHub Pages serves.
"""
import io, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from nav import nav
SRC, OUT = HERE / 'pages', HERE.parent
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:70], s.count(a)); return s.replace(a, b)

LINKS = {'Main.dc.html': '/', 'Work.dc.html': '/work.html', 'Projects.dc.html': '/projects.html',
         'Now.dc.html': '/now.html', 'About.dc.html': '/about.html'}
BLOBS = {'/_blob/17bc0a81f271b1f583c5bf2fd407b73b': '/lenin-person.webp',
         '/_blob/2edd29aea8d738451fc2eef2a5e15ead': '/modicash.png'}
PERSON = '''<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "Lenin Modino",
  "alternateName": "Lenin Modino Shinedima",
  "jobTitle": "Software and DevOps engineer",
  "worksFor": { "@type": "Organization", "name": "Instant Payments Namibia" },
  "address": { "@type": "PostalAddress", "addressLocality": "Windhoek", "addressCountry": "NA" },
  "alumniOf": { "@type": "CollegeOrUniversity", "name": "Namibia University of Science and Technology" },
  "sameAs": ["https://www.linkedin.com/in/leninmodino/", "https://github.com/leninmodino"]
}
</script>
'''

def head(title, desc, style, extra=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/anybody.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
<script>if (matchMedia('(prefers-reduced-motion: no-preference)').matches) document.documentElement.classList.add('fx');</script>
<script src="/effects.js" defer></script>
{extra}<style>
{style}
</style>
</head>
<body>
'''

def page_style(src):
    css = re.search(r'<style>\n(.*?)</style>', src, re.S).group(1)
    keep = [l for l in css.splitlines() if not l.startswith('@font-face') and l.strip() != 'body{margin:0}'
            and 'prefers-reduced-motion' not in l or l.startswith('@media (prefers-reduced-motion: reduce){.pulse')]
    return '\n'.join(keep)

def body(src):
    b = src[src.index('</helmet>') + len('</helmet>'):src.index('</x-dc>')].strip('\n')
    b = rep(b, 'min-height: 100%;">', 'min-height: 100vh;">')
    for k, v in LINKS.items(): b = b.replace(f'href="{k}"', f'href="{v}"')
    for k, v in BLOBS.items(): b = b.replace(k, v)
    assert '.dc.html' not in b and '/_blob/' not in b and '{{' not in b, 'unconverted canvas markup'
    return b + '\n'

def build(name, out, title, desc, fix=lambda b: b, extra='', script=''):
    src = rd(f'{SRC}/{name}.dc.html')
    b = fix(src[src.index('</helmet>'):src.index('</x-dc>') + 7])
    src = src[:src.index('</helmet>')] + b + src[src.index('</x-dc>') + 7:]
    wr(f'{OUT}/{out}', head(title, desc, page_style(src), extra) + body(src) + script + '</body>\n</html>\n')

# ---- Work: the power switch, without the canvas's template code
def work_fix(b):
    b = rep(b, 'aria-checked="{{ checked }}" aria-label="Power" onClick="{{ toggle }}"', 'id="power" aria-checked="true" aria-label="Power"')
    b = rep(b, '<span style="display: block; width: 84px;', '<span id="track" style="display: block; width: 84px;')
    b = rep(b, 'background: {{ trackColor }};', 'background: #D70015;')
    b = rep(b, '<span style="display: block; width: 36px;', '<span id="knob" style="display: block; width: 36px;')
    b = rep(b, 'transform: {{ knobShift }};', 'transform: translateX(36px);')
    m = re.search(r'\n *<sc-for[^>]*>\n( *<li .*?</li>)\n *</sc-for>', b, re.S)
    li = m.group(1).replace('{{ part.border }}', '#F5F5F5').replace('{{ part.bg }}', '#F5F5F5').replace('{{ part.ink }}', '#101010').replace('{{ part.state }}', 'On')
    lis = '\n'.join(li.replace('{{ part.label }}', l) for l in ('Front door', 'Apps', 'Messages', 'Storage'))
    b = b[:m.start()] + '\n' + lis + b[m.end():]
    b = rep(b, '<p aria-live="polite"', '<p id="status" aria-live="polite"')
    return rep(b, '{{ status }}', 'A pretend system, up and running. Go on, switch it off.')

SWITCH = '''<script>
// Off goes from the front door down to storage; on goes the other way.
(() => {
  const power = document.getElementById('power'), track = document.getElementById('track');
  const knob = document.getElementById('knob'), status = document.getElementById('status');
  const parts = [...document.querySelectorAll('#parts li')];
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  let on = true, busy = false;
  const paint = (li, lit) => {
    li.style.background = lit ? '#F5F5F5' : 'transparent';
    li.style.color = lit ? '#A3A3A3' === '' : lit ? '#101010' : '#A3A3A3';
    li.style.borderColor = lit ? '#F5F5F5' : '#4A4A4A';
    li.lastElementChild.textContent = lit ? 'On' : 'Off';
  };
  const say = () => {
    status.textContent = busy ? (on ? 'Starting up, storage first.' : 'Shutting down, front door first.')
      : on ? 'A pretend system, up and running. Go on, switch it off.' : 'All off, in the right order. Switch it back on.';
  };
  power.addEventListener('click', () => {
    if (busy) return;
    on = !on;
    power.setAttribute('aria-checked', String(on));
    track.style.background = on ? '#D70015' : '#4A4A4A';
    knob.style.transform = on ? 'translateX(36px)' : 'translateX(0)';
    const order = on ? [3, 2, 1, 0] : [0, 1, 2, 3];
    if (still.matches) { parts.forEach(li => paint(li, on)); say(); return; }
    busy = true; say();
    order.forEach((i, n) => setTimeout(() => {
      paint(parts[i], on);
      if (n === order.length - 1) { busy = false; say(); }
    }, 350 * (n + 1)));
  });
})();
</script>
'''.replace("lit ? '#A3A3A3' === '' : ", '')

# ---- Now: the Reading row is a placeholder until there's a book to name
def now_fix(b):
    i = b.index('>Reading</h2>'); a = b.rfind('      <article', 0, i); e = b.index('</article>\n', i) + len('</article>\n')
    return b[:a] + b[e:]

build('Main', 'index.html', 'Lenin Modino, software and DevOps engineer in Windhoek, Namibia',
      'Lenin Modino is a software and DevOps engineer in Windhoek, Namibia, who turns slow manual jobs into tools that just work.', extra=PERSON)
build('Work', 'work.html', 'Work, Lenin Modino',
      'Tools and DevOps work Lenin Modino has built or helped build at Instant Payments Namibia.', work_fix, script=SWITCH)
build('Projects', 'projects.html', 'Projects, Lenin Modino',
      'Things Lenin Modino has built outside work, including Modicash, a Spring Boot demo with tests, CI and Docker.',
      lambda b: rep(b, 'alt="Modicash showing', 'loading="lazy" alt="Modicash showing'))
build('Now', 'now.html', 'Now, Lenin Modino', 'What Lenin Modino is focused on at the moment.', now_fix)
build('About', 'about.html', 'About, Lenin Modino',
      'Seven years building software in Namibia, at Capricorn Group, FNB Namibia and Instant Payments Namibia.')

# ---- 404: the black page, with no current link
nf = (head('Page not found, Lenin Modino', 'This page doesn’t exist.', 'a{color:#F5F5F5}a:hover{color:#FF3B3B}')
  + '<div style="background: #101010; color: #F5F5F5; font-family: -apple-system, system-ui, \'Segoe UI\', sans-serif; min-height: 100vh;">\n\n'
  + nav(None, '#F5F5F5', '#FF3B3B', '#FF3B3B') + '\n\n'
  + '''  <main style="max-width: 1280px; margin: 0 auto; padding: clamp(24px, 4vw, 56px) clamp(20px, 4vw, 64px) 96px; display: flex; flex-direction: column; gap: 24px;">
    <h1 style="margin: 0; font-family: 'Anybody', system-ui, sans-serif; font-weight: 900; font-stretch: 112%; line-height: 1.05; color: #FF3B3B; font-size: clamp(48px, 9vw, 128px);">Nothing arrived here</h1>
    <p style="margin: 0; max-width: 30em; font-size: clamp(19px, 1.6vw, 23px); line-height: 1.45;">This page doesn’t exist, or the link has a typo. <a href="/" style="font-weight: 600;">Go to the home page</a>.</p>
  </main>
</div>
</body>
</html>
''')
for k, v in LINKS.items(): nf = nf.replace(f'href="{k}"', f'href="{v}"')
wr(f'{OUT}/404.html', nf)

wr(f'{OUT}/style.css', '''@font-face {
  font-family: "Anybody";
  src: url("/fonts/anybody.woff2") format("woff2");
  font-weight: 100 900;
  font-stretch: 50% 150%;
  font-display: swap;
}

/* The pages carry their own layout inline; this file holds what every page shares. */
body { margin: 0; }
img { max-width: 100%; }
a:focus-visible, button:focus-visible { outline: 3px solid currentColor; outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition: none !important; animation: none !important; }
}

/* Motion. The head script sets .fx only for people who haven't asked for reduced motion. */
@media (prefers-reduced-motion: no-preference) {
  @view-transition { navigation: auto; }
  header > a:first-child { view-transition-name: logo; }
}
.fx main article, .fx [aria-label="Pages"] > a { opacity: 0; transform: translateY(28px); transition: opacity 700ms ease, transform 700ms cubic-bezier(.2, .7, .2, 1); }
.fx main article.in, .fx [aria-label="Pages"] > a.in { opacity: 1; transform: none; }
.fx [data-run] > * { opacity: 0.2; transition: opacity 350ms ease; }
.fx [data-run].in > * { opacity: 1; }
.fx .draw { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.4s 300ms cubic-bezier(.6, 0, .2, 1) forwards; }
.fx .pop { transform-box: fill-box; transform-origin: center; transform: scale(0); animation: pop 500ms 1.6s cubic-bezier(.3, 1.6, .5, 1) forwards; }
.fx .ring { transform-box: fill-box; transform-origin: center; animation: ring 2.4s ease-in-out infinite; }
@keyframes draw { to { stroke-dashoffset: 0; } }
@keyframes pop { to { transform: scale(1); } }
@keyframes ring { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.3; transform: scale(1.05); } }
''')
wr(f'{OUT}/effects.js', '''// Scroll effects for the site. It does nothing unless the head script set .fx,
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
''')
print('built')
