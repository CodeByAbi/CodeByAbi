"""Builds the hand-designed SVGs of the profile: hero, pipeline and the glyph set
used by generate-stats.mjs. Run by hand after a design change; CI never runs it.

GitHub blocks web fonts inside README images, so all text is drawn as outlines.
Mona Sans (SIL OFL 1.1) is the source typeface and is not stored in this repo:

    npm pack @fontsource-variable/mona-sans && tar xzf fontsource-variable-*.tgz
    pip install fonttools brotli
    python .github/scripts/build-identity.py \
        package/files/mona-sans-latin-standard-normal.woff2
"""
import json
import random
import sys
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "profile"
THEMES = {
    # ink: text and main lines / mid: secondary text / line: quiet structure / paper: page colour
    "light": dict(ink="#0a0a0a", mid="#5c5c5c", line="#b4b4b4", paper="#ffffff"),
    "dark": dict(ink="#f5f5f5", mid="#a0a0a0", line="#555555", paper="#0d1117"),
}
STYLES = {"r": dict(wght=430, wdth=100), "b": dict(wght=680, wdth=108)}

font = TTFont(sys.argv[1])
cmap = font.getBestCmap()
_sets = {}


class PathPen(BasePen):
    """Emits only M/L/Q/Z, so outlines of different weights can be interpolated."""

    def __init__(self, glyphs, scale=1, dx=0, dy=0):
        super().__init__(glyphs)
        self.d, self.s, self.dx, self.dy = [], scale, dx, dy

    def p(self, pt):
        return f"{round(self.dx + pt[0] * self.s)} {round(self.dy - pt[1] * self.s)}"

    def _moveTo(self, a): self.d.append("M" + self.p(a))
    def _lineTo(self, a): self.d.append("L" + self.p(a))
    def _qCurveToOne(self, a, b): self.d.append(f"Q{self.p(a)} {self.p(b)}")
    def _closePath(self): self.d.append("Z")


def glyph(ch, wght, wdth, scale=1, x=0, y=0):
    key = (round(wght), round(wdth, 2))
    if key not in _sets:
        _sets[key] = font.getGlyphSet(location=dict(wght=key[0], wdth=key[1]))
    gs = _sets[key]
    g = gs[cmap[ord(ch)]]
    pen = PathPen(gs, scale, x, y)
    g.draw(pen)
    return g.width, "".join(pen.d)


def write(name, svg):
    (OUT / name).write_text(svg + "\n")
    print(f"{name}: {len(svg) / 1024:.1f} KB")


# ---------------------------------------------------------------- hero

def fit_width(ch, wght, slot):
    """Width-axis value at which this weight fills the same slot as the final letter."""
    lo, hi = 75.0, 125.0
    for _ in range(8):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if glyph(ch, wght, m)[0] < slot else (lo, m)
    return round((lo + hi) / 2, 1)


def hero():
    rng = random.Random(7)
    W, FINAL, WDTH, TRACK = 1200, 800, 112, -14
    second = "Wisnunggal"
    units = sum(glyph(c, FINAL, WDTH)[0] + TRACK for c in second) - TRACK
    size = W / units
    INTRO, LOOP, START = 3.6, 12.0, 6.0
    letters, n = [], 0
    for word, base in (("Abira", 170), (second, 382)):
        x = 0
        for ch in word:
            slot = glyph(ch, FINAL, WDTH)[0]

            def at(w):
                wd = WDTH if w == FINAL else fit_width(ch, w, slot)
                adv, _ = glyph(ch, w, wd)
                return glyph(ch, w, wd, size, x + (slot - adv) / 2 * size, base)[1]

            # Weights start at the minimum, overshoot, and settle: a damped oscillation.
            j = lambda a: rng.randint(-a, a)
            ws = [200, 200, 860 + j(40), 460 + j(120), 850 + j(40), 700 + j(50), FINAL, FINAL]
            d = n * 0.055
            ts = [0, d, d + .55, d + 1.1, d + 1.65, d + 2.15, d + 2.6, INTRO]
            # Then one slow ripple per loop, plus a two-frame weight glitch on three letters.
            t0 = 1.5 + n * 0.09
            lw = [FINAL, FINAL, 330, FINAL, FINAL]
            lt = [0, t0, t0 + .7, t0 + 1.5, LOOP]
            if n in (3, 8, 12):
                g = 7.5 + (0.05 if n == 8 else 0)
                lw[4:4] = [FINAL, 200, 200, 900, 900, FINAL]
                lt[4:4] = [g, g + .001, g + .1, g + .101, g + .18, g + .181]
            cache = {w: at(w) for w in {*ws, *lw}}
            ease = lambda k: ";".join([".45 0 .3 1"] * (k - 1))

            def anim(w, t, dur, extra):
                return (f'<animate attributeName="d" dur="{dur}s" {extra} calcMode="spline" '
                        f'keyTimes="{";".join(f"{v / dur:.5f}".rstrip("0").rstrip(".") or "0" for v in t)}" '
                        f'keySplines="{ease(len(t))}" values="{";".join(cache[v] for v in w)}"/>')

            letters.append((cache[FINAL],
                            f'<path d="{cache[FINAL]}">'
                            f'<animate attributeName="opacity" dur="{d + .3:.2f}s" values="0;0;1" '
                            f'keyTimes="0;{d / (d + .3):.3f};1"/>'
                            + anim(ws, ts, INTRO, 'begin="0s"')
                            + anim(lw, lt, LOOP, f'begin="{START}s" repeatCount="indefinite"')
                            + "</path>"))
            x += (slot + TRACK) * size
            n += 1
    # Subtitle: right-aligned on the first baseline.
    sub, s = "AI Engineer", 0.066
    x = W - sum(glyph(c, 480, 100)[0] for c in sub) * s
    subtitle = ""
    for c in sub:
        adv, p = glyph(c, 480, 100, s, x, 170)
        subtitle += p
        x += adv * s
    for theme, c in THEMES.items():
        write(f"hero-{theme}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 440" width="{W}" height="440" '
              f'role="img" aria-labelledby="t" fill="{c["ink"]}">'
              '<title id="t">Abira Wisnunggal, AI Engineer</title>'
              "<style>.still{display:none}@media (prefers-reduced-motion:reduce)"
              "{.still{display:inline}.move{display:none}}</style>"
              f'<g class="move">{"".join(m for _, m in letters)}'
              f'<path d="{subtitle}"><animate attributeName="opacity" dur="3.4s" '
              'keyTimes="0;.7;1" values="0;0;1"/></path></g>'
              f'<path class="still" d="{"".join(p for p, _ in letters)}{subtitle}"/></svg>')


# ------------------------------------------------------------ pipeline

class Text:
    """Lays out outlined text and collects the glyph definitions it needs."""

    def __init__(self):
        self.defs = {}

    def __call__(self, s, x, y, size, style="r", fill="ink", anchor="start"):
        adv = [glyph(c, **STYLES[style])[0] for c in s]
        k = size / 1000
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * sum(adv) * k
        out, cx = "", 0
        for ch, a in zip(s, adv):
            if ch != " ":
                gid = f"{style}{ord(ch)}"
                self.defs[gid] = glyph(ch, **STYLES[style])[1]
                out += f'<use href="#{gid}" x="{cx}"/>'
            cx += a
        return f'<g transform="translate({x:.1f} {y}) scale({k:g})" fill="{{{fill}}}">{out}</g>'


STAGES = [
    ("01", "Data ingestion", ["Data sources", "Preprocessing", "Extraction"]),
    ("02", "Knowledge & retrieval", ["Embeddings", "Vector search", "RAG"]),
    ("03", "Intelligence", ["LLM", "Reasoning", "Agent orchestration"]),
    ("04", "Engineering", ["APIs", "Backend", "Integrations"]),
    ("05", "Evaluation & operations", ["Testing", "Monitoring", "Deployment"]),
]


def pipeline():
    t = Text()
    ROW, H, CX = 212, 1070, 712
    o = []

    def path(d, stroke="ink", w=2, extra=""):
        o.append(f'<path d="{d}" fill="none" stroke="{{{stroke}}}" stroke-width="{w}" {extra}/>')

    def note(s, x, y, anchor="start"):
        o.append(t(s, x, y, 17, "r", "mid", anchor))

    for i, (num, name, items) in enumerate(STAGES):
        y = i * ROW
        if i:
            path(f"M0 {y}H400", "line", 1)
        o.append(t(num, 0, y + 46, 25, "r", "mid"))
        o.append(t(name, 48, y + 46, 27, "b"))
        for k, item in enumerate(items):
            o.append(t(item, 48, y + 84 + k * 30, 21, "r", "mid"))

    # 01 Three unlike sources are reduced to one stream of equal chunks.
    path("M572 18h38l14 14v44h-52zM610 18v14h14M582 44h32M582 54h32M582 64h20")
    path("M682 24h60v48h-60zM682 40h60M682 56h60M702 24v48M722 24v48")
    path("M800 24h56v48h-56zM800 62l18-18 14 14 8-8 16 16")
    o.append('<circle cx="842" cy="38" r="4" fill="{ink}"/>')
    note("Documents", 598, 100, "middle")
    note("Tables", 712, 100, "middle")
    note("Images", 828, 100, "middle")
    path(f"M598 112C598 140 {CX} 128 {CX} 156M{CX} 112V156M828 112C828 140 {CX} 128 {CX} 156")
    xs = [CX + (k - 3) * 44 for k in range(7)]
    path(f"M{xs[0]} 172V156H{xs[-1]}V172" + "".join(f"M{x} 156V172" for x in xs[1:-1]))
    for x in xs:
        o.append(f'<rect x="{x - 15}" y="172" width="30" height="14" fill="{{ink}}"/>')
    note("Chunks", 868, 185)

    # 02 Chunks become points. A query keeps its nearest neighbours and drops the rest.
    pts = [(566, 292), (618, 330), (676, 286), (706, 334), (752, 296), (822, 322), (862, 280)]
    near, q = {2, 3, 4}, (718, 304)
    for x, (px, py) in zip(xs, pts):
        path(f"M{x} 186C{x} 236 {px} 232 {px} {py}", "line", 1.25)
    o.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="52" fill="none" stroke="{{ink}}" stroke-width="2" stroke-dasharray="5 5"/>')
    for k, (px, py) in enumerate(pts):
        o.append(f'<circle cx="{px}" cy="{py}" r="6" fill="{{{"ink" if k in near else "paper"}}}" '
                 f'stroke="{{{"ink" if k in near else "line"}}}" stroke-width="2"/>')
    path(f"M{q[0] - 7} {q[1]}h14M{q[0]} {q[1] - 7}v14", "ink", 2)
    note("Query", 782, 366)
    path("M776 358L727 312", "mid", 1)
    note("The nearest chunks", CX + 22, 408)
    note("become the context", CX + 22, 430)

    # 03 Context enters the model; the agent loops through tools until it can answer.
    path(f"M{CX} 356V474")
    o.append(f'<circle cx="{CX}" cy="516" r="42" fill="{{ink}}"/>')
    o.append(t("LLM", CX, 524, 23, "b", "paper", "middle"))
    for x, label, edge, rim in ((540, "Reason", 636, CX - 43), (788, "Tools", 788, CX + 43)):
        out = 1 if edge > rim else -1
        path(f"M{x} 497h96v38h-96z")
        o.append(t(label, x + 48, 522, 18, "r", "ink", "middle"))
        path(f"M{rim} 508H{edge - out * 3}M{edge - out * 10} 502l{out * 7} 6 {-out * 7} 6"
             f"M{edge} 526H{rim}M{rim + out * 7} 520l{-out * 7} 6 {out * 7} 6")
    note("Loops until it can", CX + 22, 596)
    note("answer the question", CX + 22, 618)
    path(f"M{CX} 558V672")

    # 04 One contract in front, separate workers behind, other systems at the edges.
    o.append(f'<rect x="556" y="672" width="312" height="34" fill="{{ink}}"/>')
    o.append(t("API", CX, 695, 19, "b", "paper", "middle"))
    for x, label in ((604, "Queue"), (CX, "Workers"), (820, "Storage")):
        path(f"M{x} 706V732M{x - 48} 732h96v38h-96zM{x} 770V796")
        o.append(t(label, x, 757, 18, "r", "ink", "middle"))
    path(f"M604 796H820M{CX} 796V864H564V958")
    path("M868 689H918", "ink", 2, 'stroke-dasharray="5 5"')
    note("Clients", 924, 695)

    # 05 Output is measured against a threshold. Passing ships, failing goes back to retrieval.
    path("M556 972H868", "line", 1.25)
    path("M556 926H868", "mid", 1.25, 'stroke-dasharray="5 5"')
    path("M564 958L604 944 640 950 676 914 712 896 748 908 784 940 820 906 860 900", "ink", 2.5, 'stroke-linejoin="round"')
    o.append('<circle cx="784" cy="940" r="6" fill="{paper}" stroke="{ink}" stroke-width="2"/>')
    note("Threshold", 548, 932, "end")
    path("M860 900V1006M853 999l7 8 7-8")
    o.append(f'<rect x="800" y="1010" width="120" height="36" fill="{{ink}}"/>')
    o.append(t("Deploy", 860, 1034, 19, "b", "paper", "middle"))
    path("M790 943C830 962 900 958 960 958H990V304H790", "ink", 2, 'stroke-dasharray="5 5"')
    path("M800 297L789 304 800 311")
    note("Failures return", 978, 848, "end")
    note("to retrieval", 978, 870, "end")

    body = "".join(o)
    defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(t.defs.items()))
    desc = " ".join(f"{n}. {name}: {', '.join(i)}." for n, name, i in STAGES).replace("&", "and")
    for theme, c in THEMES.items():
        b = body
        for k, v in c.items():
            b = b.replace("{" + k + "}", v)
        write(f"pipeline-{theme}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {H}" width="1000" height="{H}" '
              f'role="img" aria-labelledby="t d"><title id="t">How an AI system fits together</title>'
              f'<desc id="d">{desc}</desc><defs>{defs}</defs>{b}</svg>')


# -------------------------------------------------------------- glyphs

def glyph_set():
    data = {k: {chr(c): glyph(chr(c), **v) for c in range(32, 127)} for k, v in STYLES.items()}
    path = Path(__file__).with_name("glyphs.json")
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f"glyphs.json: {path.stat().st_size / 1024:.1f} KB")


hero()
pipeline()
glyph_set()
