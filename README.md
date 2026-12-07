# DropCourse brand guidelines

A static brand portal: plain HTML, CSS and JS. There's no build step, no dependencies and no CI.

## Structure

```
index.html              every page is a <section class="page"> in here
assets/css/styles.css   brand tokens live in :root at the top
assets/js/app.js        builds the menu, prev/next links, colour values and contrast checks
assets/logos/           SVG + PNG logo files (generated)
assets/downloads/       dropcourse-logos.zip (generated)
assets/fonts/           Geist and Inter Display (SIL Open Font License)
tools/                  logo generator (not deployed)
```

## Editing

- **Change copy:** edit the text inside the page's `<section>` in `index.html`.
- **Add a page:** copy a `<section class="page">` block and give it a unique `id`, `data-group` and `data-title`. The menu updates automatically. Add `data-proposal` to show a Proposal tag in the menu.
- **Change a colour:** edit `data-hex` on the swatch. RGB, CMYK and contrast are calculated from it.
- **Regenerate logos:** `python3 tools/make_logos.py` (needs `rsvg-convert`).

## Images

Product and landscape images are currently loaded from the live Framer site (`framerusercontent.com`).
Replace them with files in `assets/images/` before the Framer site changes.

## Deploying (Vercel, free)

1. Import this repo in Vercel. Framework preset: **Other**. Leave the build command empty and keep the output directory as `.`.
2. Only `main` deploys (see `vercel.json`). Other branches create no builds.
3. There are no GitHub Actions in this repo, so it uses no CI minutes.
