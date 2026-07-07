# Mongkorn — Portfolio

A single-page portfolio site, built with plain HTML, CSS, and JavaScript
(no frameworks, no build step). Black & white theme with scroll reveals,
a typing effect, an animated particle background, and animated project
covers.

**Live site:** https://mongkornunicor-lab.github.io

## Structure

```
index.html                          Main portfolio page
css/style.css                       Theme + animations
js/main.js                          Nav, reveal, typing effect, particles, tilt
projects/flappy-bird.html           Playable Flappy Bird demo (Canvas API)
projects/super-python-bros.html     Project detail page + code preview
assets/projects/super-python-bros/  Downloadable main.py source
.github/workflows/deploy.yml        GitHub Actions deployment to Pages
```

## Featured Projects

- **Super Python Bros.** — a Mario-inspired 2D platformer written in
  Python with Pygame (tile physics, camera scrolling, enemies, procedural
  audio).
- **Flappy Bird** — a single-file vanilla JavaScript recreation using the
  Canvas API.

## Deployment

This repo deploys automatically via GitHub Actions
(`.github/workflows/deploy.yml`) on every push to `main`.

To enable it on GitHub: **Settings → Pages → Build and deployment → Source
→ GitHub Actions**. After that, every push to `main` publishes the site.

## Local preview

No build tools required — just open `index.html` in a browser, or serve
the folder locally:

```
python -m http.server 8000
```

then visit `http://localhost:8000`.
