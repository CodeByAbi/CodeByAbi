"""Lays flat technical linework and type over the Blender renders.

    pip install pillow numpy fonttools brotli resvg_py imagequant
    python plates.py demolabs waste sentiment rainfall   project plates
    python plates.py hero                                still and animated hero

Reads the renders from ARTWORK_CACHE (see scenes.py) and writes to profile/.
The animation also needs ffmpeg and gifsicle on the PATH.
"""
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

from design import (COBALT, DAY0, F1, F1_BASE, F1_GRID, F1_SCALE, GREEN, HERO_FPS, HERO_SECONDS, INK, LINE, MID,
                    OCHRE, PAPER, PROFILE, VERMILION, VIEWS, Camera, Type, floor, rasterise, svg)

CACHE = Path(os.environ.get("ARTWORK_CACHE", Path(__file__).with_name(".cache")))


# --------------------------------------------------------- flat elements

def grid(cam, reach, step=1.0, progress=1.0, centre=(0.0, 0.0)):
    """Floor coordinates, fading out from the objects that stand on them."""
    x, y = cam(floor(*centre))
    r = reach * cam.k
    out = []
    n = math.ceil(reach / step) + 1
    c = floor(*centre)
    for i in range(-n, n + 1):
        # Lines draw outward from the centre as progress runs from 0 to 1.
        p = max(0.0, min(1.0, progress * 1.6 - abs(i) / n * 0.6))
        if p <= 0:
            continue
        half, d = reach * 1.25 * p, i * step
        out.append(cam.path([(c[0] + d, c[1] - half, 0), (c[0] + d, c[1] + half, 0)]))
        out.append(cam.path([(c[0] - half, c[1] + d, 0), (c[0] + half, c[1] + d, 0)]))
    return (f'<defs><radialGradient id="fade"><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#000"/>'
            f'</radialGradient><mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{cam.w}" height="{cam.h}">'
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r * 0.56:.1f}" fill="url(#fade)"/></mask></defs>'
            f'<path d="{"".join(out)}" fill="none" stroke="{LINE}" stroke-width="{cam.w / 1280:.2f}" mask="url(#m)"/>')


def flow(cam, points, colour=INK, arrow=True, dash=False, width=3.5):
    """A connection lying on the floor, given in (u, v) floor coordinates."""
    pts = [cam(floor(*p)) for p in points]
    (x0, y0), (x1, y1) = pts[-2:]
    a = math.atan2(y1 - y0, x1 - x0)
    head = ""
    if arrow:
        s = 17
        tri = [(x1 + s * 0.6 * math.cos(a), y1 + s * 0.6 * math.sin(a))] + [
            (x1 + s * math.cos(a + d), y1 + s * math.sin(a + d)) for d in (2.55, -2.55)]
        head = '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in tri) + f'Z" fill="{colour}"/>'
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    extra = ' stroke-dasharray="4 10" stroke-linecap="round"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linejoin="round"{extra}/>{head}'


def leader(x0, y0, x1, y1):
    return (f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="5" fill="{INK}"/>')


def label(t, x, y, head, sub="", anchor="start"):
    out = t(head, x, y, 31, "bold", INK, anchor, -8)
    return out + (t(sub, x, y + 36, 27, "text", MID, anchor) if sub else "")


# -------------------------------------------------------- project plates

def floor_label(t, cam, at, s, size, along="x", anchor="middle"):
    """Type lying on the floor, reading along one of the two floor axes."""
    x, y = cam(at)
    c, k = math.sqrt(0.5), math.sqrt(0.5) * 0.5
    m = (c, k, -c, k) if along == "x" else (c, -k, c, k)
    return f'<g transform="matrix({",".join(f"{v:.4f}" for v in m)},{x:.1f},{y:.1f})">{t(s, 0, 0, size, "bold", INK, anchor)}</g>'


def demolabs(cam, t):
    red = VERMILION
    under = (flow(cam, [(-3.4, 0), (-3.0, 0), (-2.3, 0.7)], red)
             + flow(cam, [(-3.0, 0), (-2.45, -0.55)], red)
             + flow(cam, [(-0.95, 1.1), (0.15, 0), (0.72, 0)], red)
             + flow(cam, [(-0.95, -1.1), (0.15, 0)], red, arrow=False)
             + flow(cam, [(3.95, 0), (4.25, 0), (4.95, 0.7)], red)
             + flow(cam, [(4.25, 0), (4.6, -0.35)], red))
    x = lambda u: cam(floor(u, 0))[0]
    over = (label(t, x(-6.62), 588, "Queue", "RabbitMQ and Celery")
            + label(t, x(-3.32), 86, "Vector search", "pgvector")
            + label(t, x(-2.85), 700, "Text-to-SQL", "SELECT only", "end")
            + label(t, x(2.35), 655, "Language model", "Azure OpenAI", "middle")
            + label(t, x(4.45), 200, "Answer")
            + label(t, x(4.45), 706, "Chart"))
    return under, over


def waste(cam, t):
    under = (flow(cam, [(-4.15, -0.1), (-3.3, -0.1)], GREEN) + flow(cam, [(1.55, 0.0), (2.45, 0.0)], GREEN))
    x = lambda u: cam(floor(u, 0))[0]
    # Detection corners around the item
    cx, cy = cam((*floor(-5.35, -0.1)[:2], 0.98))
    w, h, c = 66, 112, 26
    marks = "".join(f"M{cx + sx * w} {cy + sy * (h - c)}V{cy + sy * h}H{cx + sx * (w - c)}" for sx in (-1, 1) for sy in (-1, 1))
    bx, by = cam((*[a + (4 - 2) * d for a, d in zip(floor(-0.75, 0.1)[:2], (0.88, 0.34))], 2.25))
    over = (f'<path d="{marks}" fill="none" stroke="{VERMILION}" stroke-width="4.5"/>'
            + label(t, x(-6.32), 640, "One image", "384 × 384 px")
            + label(t, x(-2.95), 104, "Five folds, five models", "Green blocks are held out for validation")
            + leader(bx + 34, 164, bx + 34, by - 12)
            + label(t, x(4.62), 196, "Recyclable", "9,999 images")
            + label(t, x(6.9), 624, "Electronic", "3,961 images", "end")
            + label(t, x(4.6), 722, "Organic", "12,567 images"))
    return under, over


def sentiment(cam, t):
    under = flow(cam, [(-4.55, 0.05), (1.62, 0.05)], OCHRE, width=5)
    x = lambda u: cam(floor(u, 0))[0]
    over = (label(t, x(-7.05), 692, "830 reviews", "Indonesian marketplace")
            + label(t, x(-3.7), 692, "Six cleaning steps", "Slang to standard words, then stems")
            + label(t, x(1.62), 122, "Test F1", "Bars start at 0.80"))
    c = floor(*F1_GRID)
    for f1, dx, dy in F1.values():
        px, py = cam((c[0] + dx, c[1] + dy, 0.16 + (f1 - F1_BASE) * F1_SCALE))
        px += 18 if (dx, dy) == (0.8, 0.8) else 0  # clear of the bar in front
        over += t(f"{f1:.3f}", px, py + 11, 32, "bold", INK, "middle", -8)
    # Axis names lie on the floor along the two front edges of the base
    front, side = c[1] - 1.75 - 0.42, c[0] + 1.75 + 0.42
    for dx, name in ((-0.8, "Bayes"), (0.95, "Logistic")):
        under += floor_label(t, cam, (c[0] + dx, front, 0), name, 35, "x")
    for dy, name in ((-0.9, "TF-IDF"), (0.85, "Counts")):
        under += floor_label(t, cam, (side, c[1] + dy, 0), name, 35, "y")
    return under, over


def rainfall(cam, t):
    x = lambda u: cam(floor(u, 0))[0]
    under = (flow(cam, [(-2.58, -1.6), (-2.58, 1.35), (-1.25, 1.35)], COBALT)
             + flow(cam, [(1.2, 1.35), (1.95, 1.35)], COBALT)
             + flow(cam, [(3.35, 1.35), (4.15, 1.35)], COBALT)
             + flow(cam, [(5.95, 0.3), (5.95, -2.55), (5.32, -2.55)], COBALT, dash=True))
    top = lambda u, z, v=1.35: cam((*floor(u, v)[:2], z))[1]
    over = (label(t, x(-5.95), 716, "Ten years of station days", "113 inputs per day after encoding")
            + label(t, x(0.15), top(0.15, 3.35), "16 units", "", "middle")
            + label(t, x(2.75), top(2.75, 3.0), "8 units", "", "middle")
            + label(t, x(4.75), top(4.75, 2.5), "No rain", "", "middle")
            + label(t, x(5.95), top(5.95, 1.95), "Rain", "", "middle")
            + label(t, x(DAY0 + 12 * 0.86), 716, "Tomorrow", "", "middle"))
    return under, over


PROJECTS = {  # name: (file, number, dominant colour, flat layer)
    "demolabs": ("01-demolabs-ai-chatbot", "01", VERMILION, demolabs),
    "waste": ("02-waste-image-classification", "02", GREEN, waste),
    "sentiment": ("03-indonesian-review-sentiment", "03", OCHRE, sentiment),
    "rainfall": ("04-rainfall-prediction", "04", COBALT, rainfall),
}


def compose(render, under, over, t, size, scale=1.0, at=(0, 0)):
    w, h = size
    ground = rasterise(svg(w, h, f'<rect width="{w}" height="{h}" fill="{PAPER}"/>{under}', t.render_defs()), scale)
    if render:
        ground.alpha_composite(render, at)
    ground.alpha_composite(rasterise(svg(w, h, over, t.render_defs()), scale))
    return ground.convert("RGB")


def plate(name, draft=False):
    file, number, accent, layer = PROJECTS[name]
    view = VIEWS[name]
    cam, t = Camera(**view), Type()
    size = (view["width"], view["height"])
    render = Image.open(CACHE / name / ("draft.png" if draft else "still.png")).convert("RGBA").resize(size)
    under, over = layer(cam, t)
    over += t(number, size[0] - 52, 122, 118, "display", accent, "end", -22)
    under = grid(cam, 8.4, 1.0, centre=(0, 0.2)) + under
    out = PROFILE / "projects" / f"{file}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    save_png(compose(render, under, over, t, size), out)


def to_palette(image):
    """256 colours with error diffusion: a third of the size, no visible banding."""
    import imagequant
    small = imagequant.quantize_pil_image(image.convert("RGBA"), dithering_level=1.0, max_colors=256, min_quality=0,
                                          max_quality=100)
    small.info.pop("transparency", None)
    return small


def save_png(image, path):
    to_palette(image).save(path, optimize=True)
    print(f"{path.relative_to(PROFILE)}: {image.width} x {image.height}, {path.stat().st_size / 1024:.0f} KB")


# ------------------------------------------------------------------ hero

HERO_W, HERO_H, ART_X = 1280, 720, 1280 - VIEWS["hero"]["width"] + 14
FEATHER = 110  # left edge of the render, where its soft shadow layer fades into the paper
START, TOTAL = 0.6, 6.0  # when the sculpture starts forming, and the length of the sequence


def ease(t, start, length):
    x = min(1.0, max(0.0, (t - start) / length))
    return 1 - (1 - x) ** 4


def reveal(t, s, x, y, size, style, k, colour=INK, track=0):
    """Type rising from behind its own baseline."""
    if k <= 0:
        return ""
    clip = f"c{round(y)}"
    return (f'<clipPath id="{clip}"><rect x="0" y="{y - size:.1f}" width="{HERO_W}" height="{size * 1.24:.1f}"/></clipPath>'
            f'<g clip-path="url(#{clip})">{t(s, x, y + size * 1.25 * (1 - k), size, style, colour, track=track)}</g>')


def load_art(path):
    """Fade the render's left edge, which holds nothing but faint shadow."""
    import numpy as np
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    n = round(FEATHER * a.shape[1] / VIEWS["hero"]["width"])
    x = np.linspace(0, 1, n)
    a[:, :n, 3] = (a[:, :n, 3] * (x * x * (3 - 2 * x))).round().astype("uint8")
    return Image.fromarray(a, "RGBA")


def hero_frame(seconds, render, scale=1):
    """The whole composition at one moment; any time past TOTAL is the final state."""
    t, x = Type(), 60
    cam = Camera(HERO_W, HERO_H, HERO_W / (VIEWS["hero"]["width"] / VIEWS["hero"]["span"]))
    # Line the flat camera up with the sculpture's position on the wider canvas.
    cu, cv = VIEWS["hero"]["centre"]
    art_mid = ART_X + VIEWS["hero"]["width"] / 2
    cam.centre = (cu - (art_mid - HERO_W / 2) / cam.k, cv)
    under = grid(cam, 7.4, 1.0, ease(seconds, 0.0, 1.6), centre=(-0.4, 0.1))
    over = (reveal(t, "ABIRA", x, 135, 99, "display", ease(seconds, 2.3, 1.1), track=-32)
            + reveal(t, "WISNUNGGAL", x, 228, 99, "display", ease(seconds, 2.5, 1.1), track=-32)
            + reveal(t, "AI ENGINEER", x, 616, 33, "bold", ease(seconds, 3.2, 0.9))
            + reveal(t, "Building Intelligent Systems.", x, 660, 30, "text", ease(seconds, 3.4, 0.9), MID))
    return compose(render, under, over, t, (HERO_W, HERO_H), scale, (round(ART_X * scale), 0))


def hero():
    out = PROFILE / "hero"
    out.mkdir(parents=True, exist_ok=True)
    save_png(hero_frame(TOTAL, load_art(CACHE / "hero" / "still.png"), 2), out / "hero-still.png")
    renders = [load_art(CACHE / "hero" / f"frame-{i:03d}.png")
               for i in range(round(HERO_FPS * HERO_SECONDS) + 1)]
    with tempfile.TemporaryDirectory() as tmp:
        last = round(4.7 * HERO_FPS)  # nothing moves after this
        for i in range(last + 1):
            n = i - round(START * HERO_FPS)
            hero_frame(i / HERO_FPS, renders[min(n, len(renders) - 1)] if n >= 0 else None).save(f"{tmp}/{i:03d}.png")
        gif = f"{tmp}/raw.gif"
        graph = "split[a][b];[a]palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(HERO_FPS), "-i", f"{tmp}/%03d.png",
                        "-vf", graph, "-loop", "-1", gif], check=True)
        # Plays once: no loop extension, and the last frame stays on screen. Motion
        # hides lossy compression; the last frame is stored clean, with its own palette.
        moving, rest = f"{tmp}/moving.gif", f"{tmp}/rest.gif"
        to_palette(Image.open(f"{tmp}/{last:03d}.png")).save(rest)
        subprocess.run(["gifsicle", "-O3", "--lossy=40", f"-d{100 // HERO_FPS}", gif, f"#0-{last - 1}", "-o", moving], check=True)
        hold = round((TOTAL - last / HERO_FPS) * 100)
        # Joined without -O, which would undo the compression above.
        subprocess.run(["gifsicle", "--no-warnings", "--no-loopcount", moving, f"-d{hold}", rest,
                        "-o", str(out / "hero.gif")], check=True)
    print(f"hero/hero.gif: {HERO_W} x {HERO_H}, {last + 1} frames, {(out / 'hero.gif').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    draft = "--draft" in sys.argv
    for name in [a for a in sys.argv[1:] if not a.startswith("--")]:
        hero() if name == "hero" else plate(name, draft)
