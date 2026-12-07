"""Generate Dropcourse logo files from the verified path data.

Run:  python3 tools/make_logos.py
Writes SVG + PNG files into assets/logos and a zip into assets/downloads.
"""
import os, subprocess, zipfile
from logo_paths import WORDMARK, MARK

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "logos")
COLORS = {"white": "#FFFFFF", "black": "#000000", "blue": "#208DE8"}

FULL_W, FULL_H = 127.978, 23.373
MARK_W, MARK_H = 21.589, 18.123
WM_X0 = 24.903           # wordmark left edge in the full logo
WM_W = FULL_W - WM_X0    # 103.075


def paths(ds, fill, transform=None):
    t = f' transform="{transform}"' if transform else ""
    inner = "".join(f'<path d="{d}" fill="{fill}"/>' for d in ds)
    return f"<g{t}>{inner}</g>"


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" '
            f'role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n')


def full(fill):
    return svg(FULL_W, FULL_H, paths(WORDMARK + MARK, fill), "dropcourse")


def mark(fill):
    return svg(MARK_W, MARK_H, paths(MARK, fill), "dropcourse mark")


def stacked(fill):
    s = 1.7                                   # mark scale relative to the wordmark
    mw, mh = MARK_W * s, MARK_H * s
    gap = 5.0
    w = WM_W
    body = paths(MARK, fill, f"translate({(w - mw) / 2:.3f} 0) scale({s})")
    body += paths(WORDMARK, fill, f"translate({-WM_X0:.3f} {mh + gap:.3f})")
    return svg(w, mh + gap + FULL_H, body, "dropcourse stacked logo")


def app_icon(size=512):
    r = size * 0.225
    mw = size * 0.56
    s = mw / MARK_W
    mh = MARK_H * s
    x, y = (size - mw) / 2, (size - mh) / 2 + size * 0.01
    body = (
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#2E9AF0"/><stop offset="0.55" stop-color="#208DE8"/>'
        '<stop offset="1" stop-color="#347AE3"/></linearGradient></defs>'
        f'<rect width="{size}" height="{size}" rx="{r:.1f}" fill="url(#g)"/>'
        + paths(MARK, "#FFFFFF", f"translate({x:.2f} {y:.2f}) scale({s:.4f})")
    )
    return svg(size, size, body, "dropcourse app icon")


def write(rel, content):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(content)
    return p


def png(src, dst, width=None, height=None):
    args = ["rsvg-convert", src, "-o", dst]
    if width:
        args[1:1] = ["-w", str(width)]
    if height:
        args[1:1] = ["-h", str(height)]
    subprocess.run(args, check=True)


def main():
    made = []
    for name, hexv in COLORS.items():
        made.append(write(f"full/dropcourse-logo-{name}.svg", full(hexv)))
        made.append(write(f"mark/dropcourse-mark-{name}.svg", mark(hexv)))
    for name in ("white", "black"):
        made.append(write(f"stacked/dropcourse-stacked-{name}.svg", stacked(COLORS[name])))
    icon = write("app-icon/dropcourse-app-icon.svg", app_icon())
    made.append(icon)

    # PNG exports
    for name in COLORS:
        png(os.path.join(OUT, f"full/dropcourse-logo-{name}.svg"),
            os.path.join(OUT, f"full/dropcourse-logo-{name}@1200w.png"), width=1200)
        png(os.path.join(OUT, f"mark/dropcourse-mark-{name}.svg"),
            os.path.join(OUT, f"mark/dropcourse-mark-{name}@512w.png"), width=512)
    for px in (1024, 512, 256, 180, 64, 48, 32, 16):
        png(icon, os.path.join(OUT, f"app-icon/dropcourse-app-icon-{px}.png"), width=px)

    # Favicon for the portal itself
    png(icon, os.path.join(ROOT, "favicon.png"), width=64)
    with open(os.path.join(ROOT, "favicon.svg"), "w") as f:
        f.write(app_icon())

    # Zip everything under assets/logos
    dl = os.path.join(ROOT, "assets", "downloads")
    os.makedirs(dl, exist_ok=True)
    zp = os.path.join(dl, "dropcourse-logos.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(OUT):
            for fn in sorted(files):
                full_p = os.path.join(base, fn)
                z.write(full_p, os.path.join("dropcourse-logos", os.path.relpath(full_p, OUT)))
    print("ok", len(made), "svgs;", zp)


if __name__ == "__main__":
    main()
