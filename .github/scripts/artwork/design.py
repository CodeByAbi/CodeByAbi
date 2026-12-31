"""Shared design kit: palette, outlined Inter type, SVG helpers and the camera
projection that lets flat linework line up with the Blender renders.

GitHub blocks web fonts inside README images, so every letter is drawn as an
outline. Inter (SIL OFL 1.1) is not stored in this repo; point INTER_FONT at the
variable font from npm:

    npm pack @fontsource-variable/inter && tar xzf fontsource-variable-inter-*.tgz
    export INTER_FONT=$PWD/package/files/inter-latin-opsz-normal.woff2
"""
import math
import os
from functools import lru_cache
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[3]
PROFILE = ROOT / "profile"

PAPER, INK = "#F5F4EF", "#171B22"
VERMILION, COBALT, OCHRE, GREEN = "#E45745", "#2864DC", "#E6B84A", "#43866B"
MID = "#5B5F67"    # secondary text, 6:1 on paper
LINE = "#C9C6BA"   # hairlines and the floor grid

# name: (weight, optical size)
STYLES = {
    "display": (780, 32),
    "head": (680, 32),
    "bold": (640, 18),
    "text": (460, 14),
}


# ------------------------------------------------------------------ type

class _PathPen(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.d = []

    @staticmethod
    def _p(pt):
        return f"{round(pt[0])} {round(-pt[1])}"

    def _moveTo(self, a): self.d.append("M" + self._p(a))
    def _lineTo(self, a): self.d.append("L" + self._p(a))
    def _qCurveToOne(self, a, b): self.d.append(f"Q{self._p(a)} {self._p(b)}")
    def _curveToOne(self, a, b, c): self.d.append(f"C{self._p(a)} {self._p(b)} {self._p(c)}")
    def _closePath(self): self.d.append("Z")


@lru_cache(maxsize=None)
def _font():
    font = TTFont(os.environ["INTER_FONT"])
    return font, font.getBestCmap(), font["head"].unitsPerEm


@lru_cache(maxsize=None)
def _glyph_set(style):
    weight, opsz = STYLES[style]
    return _font()[0].getGlyphSet(location={"wght": weight, "opsz": opsz})


@lru_cache(maxsize=None)
def glyph(char, style):
    """Advance width and outline of one glyph, both per 1000 units of em."""
    _, cmap, upm = _font()
    glyphs = _glyph_set(style)
    g = glyphs[cmap[ord(char)]]
    pen = _PathPen(glyphs)
    g.draw(_Scale(pen, 1000 / upm))
    return g.width * 1000 / upm, "".join(pen.d)


def _Scale(pen, k):
    from fontTools.pens.transformPen import TransformPen
    return TransformPen(pen, (k, 0, 0, k, 0, 0))


class Type:
    """Sets outlined text and collects the <defs> that text needs."""

    def __init__(self):
        self.defs = {}

    @staticmethod
    def width(s, size, style="text", track=0):
        return sum(glyph(c, style)[0] + track for c in s) * size / 1000 - track * size / 1000

    def __call__(self, s, x, y, size, style="text", fill=INK, anchor="start", track=0, extra=""):
        k = size / 1000
        x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * self.width(s, size, style, track)
        out, cx = [], 0
        for c in s:
            advance, d = glyph(c, style)
            if d:
                gid = f"{style[0]}{ord(c)}"
                self.defs[gid] = d
                out.append(f'<use href="#{gid}" x="{cx:.4g}"/>')
            cx += advance + track
        return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4g})" fill="{fill}"{extra}>{"".join(out)}</g>'

    def render_defs(self):
        return "<defs>" + "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.defs.items())) + "</defs>"


# ------------------------------------------------------------ projection

ELEVATION = math.radians(30)  # 2:1 dimetric, the classic technical-drawing angle


def floor(u, v, z=0.0):
    """World point from screen-aligned floor axes: u runs right, v runs away."""
    return ((u - v) / math.sqrt(2), (u + v) / math.sqrt(2), z)


class Camera:
    """Orthographic camera shared by Blender and the 2D layer."""

    def __init__(self, width, height, span, centre=(0.0, 0.0)):
        self.w, self.h, self.span, self.centre = width, height, span, centre
        self.k = width / span  # pixels per world unit

    def __call__(self, p):
        x, y, z = p
        u, v = (x + y) / math.sqrt(2), (y - x) / math.sqrt(2)
        up = v * math.sin(ELEVATION) + z * math.cos(ELEVATION)
        return (self.w / 2 + (u - self.centre[0]) * self.k,
                self.h / 2 - (up - self.centre[1]) * self.k)

    def path(self, points, close=False):
        pts = [self(p) for p in points]
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ("Z" if close else "")


# ---------------------------------------------------------------- scenes

_PLATE = dict(width=1600, height=800, span=14.6)
VIEWS = {
    "hero": dict(width=880, height=720, span=9.61, centre=(-0.535, 1.92)),
    "demolabs": _PLATE | dict(centre=(0.1, 1.12)),
    "waste": _PLATE | dict(centre=(0.15, 1.15)),
    "sentiment": _PLATE | dict(centre=(-0.15, 1.0)),
    "rainfall": _PLATE | dict(span=15.2, centre=(-0.1, 0.78)),
}
HERO_FPS, HERO_SECONDS = 20, 3.8  # length of the 3D formation

# Test F1 from the sentiment notebook, and each bar's place on the 2 x 2 base.
F1 = {"bow_nb": (0.9057, -0.8, 0.8), "bow_lr": (0.8511, 0.8, 0.8),
      "tfidf_nb": (0.9172, -0.8, -0.8), "tfidf_lr": (0.8828, 0.8, -0.8)}
F1_BASE, F1_SCALE, F1_GRID = 0.80, 20.0, (4.35, 0.0)  # bars start at 0.80, and the plate says so

# Illustrative run of days for the rainfall plate, not measured data.
DAYS, DAY0 = (0.5, 0.35, 1.3, 1.65, 0.7, 0.4, 0.3, 0.95, 1.45, 0.6, 0.4, 0.55), -5.6


# ---------------------------------------------------------------- output

def svg(width, height, body, defs="", attrs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}"{attrs}>{defs}{body}</svg>')


def rasterise(markup, scale=1):
    """SVG string to a Pillow RGBA image."""
    import io
    import resvg_py
    from PIL import Image
    data = resvg_py.svg_to_bytes(svg_string=markup, zoom=scale)
    return Image.open(io.BytesIO(bytes(data))).convert("RGBA")


def export_glyphs():
    """Glyph set for generate-stats.mjs, which draws the daily activity chart in CI."""
    import json
    data = {key: {chr(c): glyph(chr(c), style) for c in range(32, 127)} for key, style in (("r", "text"), ("b", "head"))}
    path = Path(__file__).resolve().parents[1] / "glyphs.json"
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f"glyphs.json: {path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    export_glyphs()
