# Design source

The site is designed on a Design canvas in Claude. `pages/` holds copies of its five page boards (Home is `Main.dc.html`).

To change the site: edit the canvas, copy the changed boards into `pages/`, then run

    python design/build.py

It rewrites `index.html`, `work.html`, `projects.html`, `now.html`, `about.html`, `404.html`, `style.css` and `effects.js` in the repo root. Edit those through the build, not by hand, or the next build will undo the change.
