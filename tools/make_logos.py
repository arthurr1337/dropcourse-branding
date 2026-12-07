"""Generate every DropCourse logo file from the official artwork.

Sources (exported from the "One Sheet Brand Guideline" in Figma):
  tools/source/dropcourse-logo-primary.svg   cap #104BFF + black wordmark, 511 x 94
  tools/source/dropcourse-logo-stacked.svg   cap above wordmark, 218 x 191

Run:  python3 tools/make_logos.py   (needs rsvg-convert)
Writes SVG + PNG files into assets/logos, favicons into the site root,
and assets/downloads/dropcourse-logos.zip.
"""
import os, re, shutil, subprocess, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "tools", "source")
OUT = os.path.join(ROOT, "assets", "logos")

LOGO_BLUE = "#104BFF"
VARIANTS = {"colour": None, "black": "#000000", "white": "#FFFFFF"}

# Bounding boxes measured from the source paths
MARK_W, MARK_H = 86.204, 72.545           # cap in the primary logo


def read_paths(name):
    s = open(os.path.join(SRC, f"dropcourse-logo-{name}.svg")).read()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    paths = re.findall(r'<path d="([^"]+)" fill="([^"]+)"/>', s)
    return vb, [(d, LOGO_BLUE if f.upper() == LOGO_BLUE else "#000000") for d, f in paths]


def svg(viewbox, paths, fill_override, title, extra=""):
    w, h = viewbox.split()[2:]
    body = "".join(f'<path d="{d}" fill="{fill_override or f}"/>' for d, f in paths)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{viewbox}" '
            f'fill="none" role="img" aria-label="{title}"><title>{title}</title>{extra}{body}</svg>\n')


def app_icon(mark_paths, size=512):
    r = size * 0.225
    mw = size * 0.68   # cap width as a share of the icon
    s = mw / MARK_W
    mh = MARK_H * s
    x, y = (size - mw) / 2, (size - mh) / 2 + size * 0.01
    inner = "".join(f'<path d="{d}" fill="#FFFFFF"/>' for d, _ in mark_paths)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
        'role="img" aria-label="dropcourse app icon"><title>dropcourse app icon</title>'
        # Brand gradient: linear, left to right, #004CFF -> #007CEB
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#004CFF"/><stop offset="1" stop-color="#007CEB"/>'
        '</linearGradient></defs>'
        f'<rect width="{size}" height="{size}" rx="{r:.1f}" fill="url(#g)"/>'
        f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.4f})">{inner}</g></svg>\n'
    )


def write(rel, content):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(content)
    return p


def png(src, dst, width):
    subprocess.run(["rsvg-convert", "-w", str(width), src, "-o", dst], check=True)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)

    vb_p, primary = read_paths("primary")
    vb_s, stacked = read_paths("stacked")
    mark = [(d, f) for d, f in primary if f == LOGO_BLUE]

    for v, fill in VARIANTS.items():
        p = write(f"primary/dropcourse-logo-{v}.svg", svg(vb_p, primary, fill, "dropcourse"))
        png(p, p.replace(".svg", "@1200w.png"), 1200)
        p = write(f"stacked/dropcourse-stacked-{v}.svg", svg(vb_s, stacked, fill, "dropcourse stacked logo"))
        png(p, p.replace(".svg", "@800w.png"), 800)
        p = write(f"mark/dropcourse-mark-{v}.svg",
                  svg(f"0 0 {MARK_W} {MARK_H}", mark, fill, "dropcourse mark"))
        png(p, p.replace(".svg", "@512w.png"), 512)

    icon = write("app-icon/dropcourse-app-icon.svg", app_icon(mark))
    for px in (1024, 512, 256, 180, 64, 48, 32, 16):
        png(icon, os.path.join(OUT, f"app-icon/dropcourse-app-icon-{px}.png"), px)

    # Favicons for the portal itself
    shutil.copy(icon, os.path.join(ROOT, "favicon.svg"))
    png(icon, os.path.join(ROOT, "favicon.png"), 64)

    # One zip with everything
    dl = os.path.join(ROOT, "assets", "downloads")
    os.makedirs(dl, exist_ok=True)
    zp = os.path.join(dl, "dropcourse-logos.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in sorted(os.walk(OUT)):
            for fn in sorted(files):
                fp = os.path.join(base, fn)
                z.write(fp, os.path.join("dropcourse-logos", os.path.relpath(fp, OUT)))
    print("ok", zp)


if __name__ == "__main__":
    main()
