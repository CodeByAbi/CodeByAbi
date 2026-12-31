"""Builds the hand-designed SVGs of the profile: hero, pipeline, link buttons,
divider and the glyph set used by the daily scripts. Run by hand after a design change; CI never runs it.

GitHub blocks web fonts inside README images, so all text is drawn as outlines.
Mona Sans (SIL OFL 1.1) is the source typeface and is not stored in this repo:

    npm pack @fontsource-variable/mona-sans && tar xzf fontsource-variable-*.tgz
    pip install fonttools brotli
    python .github/scripts/build-identity.py \
        package/files/mona-sans-latin-standard-normal.woff2 \
        package/files/mona-sans-latin-standard-italic.woff2
"""
import json
import re
import sys
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "profile"
C = dict(
    navy="#101820", graphite="#252a30", steel="#4a525b", silver="#a7adb4", white="#f5f3ef",
    red="#d62828", orange="#f05a28", amber="#f2b544",
)
# r: supporting text / b: slanted display text. The third value picks the font file.
STYLES = {"r": (450, 100, 0), "b": (820, 106, 1)}
SLANT = 0.207  # tan of the italic angle, shared by every cut and stripe

fonts = [TTFont(f) for f in sys.argv[1:3]]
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


def glyph(ch, wght, wdth, face=0, scale=1, x=0, y=0):
    key = (round(wght), round(wdth, 2), face)
    if key not in _sets:
        _sets[key] = fonts[face].getGlyphSet(location=dict(wght=key[0], wdth=key[1]))
    gs = _sets[key]
    g = gs[fonts[face].getBestCmap()[ord(ch)]]
    pen = PathPen(gs, scale, x, y)
    g.draw(pen)
    return g.width, "".join(pen.d)


def write(name, svg):
    (OUT / name).write_text(svg + "\n")
    print(f"{name}: {len(svg) / 1024:.1f} KB")


# ---------------------------------------------------------------- hero

def slab(x, y, w, h, fill, extra=""):
    """A bar cut at the italic angle: the one shape shared by all assets."""
    k = h * SLANT
    return f'<path d="M{x + k:.1f} {y}h{w}l{-k:.1f} {h}h{-w}z" fill="{fill}"{extra}'


def animate(attr, times, values, dur, begin=0, repeat=False, ease=".16 1 .3 1", mode="spline", kind=None):
    tag = "animateTransform" if kind else "animate"
    out = (f'<{tag} attributeName="{attr}"' + (f' type="{kind}"' if kind else "")
           + f' begin="{begin}s" dur="{dur}s" calcMode="{mode}"'
           f' keyTimes="{";".join(f"{t / dur:.4f}".rstrip("0").rstrip(".") for t in times)}"'
           f' values="{";".join(map(str, values))}"')
    if mode == "spline":
        out += f' keySplines="{";".join([ease] * (len(times) - 1))}"'
    return out + (' repeatCount="indefinite"' if repeat else "") + "/>"


def ink(d):
    """Left and right edge of an outline, so lines align on ink and not on side bearings."""
    xs = [int(v) for v in re.findall(r"(-?\d+) -?\d+", d)]
    return min(xs), max(xs)


def hero():
    W, H, PAD, TRACK = 1200, 640, 48, -10
    LOOP = 9
    # ABIRA heats up from red to white, WISNUNGGAL cools down from amber to red.
    lines = [("ABIRA", 125, 288, ["red", "orange", "amber", "white"]),
             ("WISNUNGGAL", 75, 492, ["amber", "amber", "orange", "red"])]
    moving, still, clips, n = "", "", "", 0
    for li, (word, wdth, base, heat) in enumerate(lines):
        heat = [C[c] for c in heat]
        final = heat[-1]
        adv = sum(glyph(c, 900, wdth, 1)[0] + TRACK for c in word[:-1])
        left = ink(glyph(word[0], 900, wdth, 1)[1])[0]
        right = adv + ink(glyph(word[-1], 900, wdth, 1)[1])[1]
        size = (W - 2 * PAD) / (right - left)
        cap = 729 * size
        clips += (f'<clipPath id="line{li}"><path d="M0 {base - cap - 6:.0f}H{W}V{base + 6}H0z"/></clipPath>')
        moving += f'<g clip-path="url(#line{li})">'
        outline, x = "", PAD - left * size
        for ch in word:
            slot, d = glyph(ch, 900, wdth, 1, size, x, base)
            thin_w = glyph(ch, 200, wdth, 1)[0]
            thin = glyph(ch, 200, wdth, 1, size, x + (slot - thin_w) * size / 2, base)[1]
            outline += d
            # Dark first. Then each letter rises out of its line, gains weight and
            # runs through the heat colours to its resting one.
            t = .5 + n * .085
            end = 3.2
            moving += (
                f'<path d="{d}" fill="{final}">'
                + animate("transform", [0, t, t + .8, end], [f"{-SLANT * (cap + 14):.0f} {cap + 14:.0f}"] * 2 + ["0 0"] * 2, end, kind="translate")
                + animate("d", [0, t + .1, t + .95, end], [thin, thin, d, d], end, ease=".6 0 .2 1")
                + animate("fill", [0, t + .3, t + .75, t + 1.15, t + 1.55, end + .1],
                          [heat[0], heat[0], heat[1], heat[2], final, final], end + .1, ease=".4 0 .6 1")
                + "</path>")
            x += (slot + TRACK) * size
            n += 1
        moving += "</g>"
        still += f'<path d="{outline}" fill="{final}"/>'

    # Light sweep: the livery itself crosses the letters, visible only inside them.
    sweep = ('<g clip-path="url(#name)"><g>'
             + slab(-520, 0, 210, H, C["orange"], "/>") + slab(-312, 0, 120, H, C["amber"], "/>")
             + slab(-194, 0, 46, H, C["white"], "/>")
             + animate("transform", [0, 1.9, LOOP], ["0 0", "1860 0", "1860 0"], LOOP, 3.5, True, ".5 0 .3 1", kind="translate")
             + "</g></g>")

    # Glitch: two slices of the name slip sideways for three frames, then lock back.
    # It fires once as the colours settle, then once per loop.
    glitch = ""
    for k, (y, h, dx) in enumerate(((168, 30, 26), (404, 24, -22))):
        clips += f'<clipPath id="cut{k}"><path d="M0 {y}H{W}V{y + h}H0z"/></clipPath>'
        slip = [f"{dx} 0", f"{-dx // 2} 0", f"{dx // 3} 0", "0 0"]
        first, later = 2.72 + k * .05, 9.4 + k * .05

        def fire(attr, times, values, kind=None):
            return (animate(attr, times + [.3], values, .3, first, mode="discrete", kind=kind)
                    + animate(attr, times + [LOOP], values, LOOP, later, True, mode="discrete", kind=kind))

        glitch += (f'<g opacity="0"><path d="M0 {y}H{W}V{y + h}H0z" fill="{C["navy"]}"/>'
                   f'<g clip-path="url(#cut{k})"><g><use href="#still"/>'
                   + fire("transform", [0, .07, .14], slip, "translate")
                   + "</g></g>" + fire("opacity", [0, .21], [1, 0, 0]) + "</g>")

    # Subtitle under the name, wiped in; the livery runs from it to the edge.
    sub, s = "AI ENGINEER", .068
    x = PAD - ink(glyph("A", 640, 118, 1)[1])[0] * s
    title = ""
    for c in sub:
        adv, p = glyph(c, 640, 118, 1, s, x, 580)
        title += p
        x += (adv + 60) * s
    clips += ('<clipPath id="wipe">' + slab(0, 510, 1200, 100, "#fff", ">")
              + animate("transform", [0, 3, 3.9], ["-1260 0", "-1260 0", "0 0"], 3.9, ease=".5 0 .1 1", kind="translate")
              + "</path></clipPath>")
    y, h, right = 580 - 50, 50, W - PAD
    x0 = x + 40
    red, orange = (right - x0) * .72, (right - x0) * .14
    w3 = right - x0 - red - orange - 20 - h * SLANT
    bars = (slab(x0, y, red, h, C["red"], "/>")
            + slab(x0 + red + 10, y, orange, h, C["orange"], "/>")
            + slab(x0 + red + orange + 20, y, w3, h, C["amber"], "/>"))
    clips += f'<clipPath id="bars">{bars}</clipPath>'
    # Ambient: a slow highlight travels along the livery between sweeps.
    run = ('<g clip-path="url(#bars)">' + slab(x0 - 160, y, 110, h, C["orange"], ">")
           + animate("transform", [0, 3.2, 4.5], ["0 0", f"{right - x0 + 200:.0f} 0", f"{right - x0 + 200:.0f} 0"], 4.5, 4.5, True, ".4 0 .6 1", kind="translate")
           + "</path></g>")
    footer = f'<path d="{title}" fill="{C["white"]}"/>{bars}'

    write("hero.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">'
          '<title id="t">Abira Wisnunggal, AI Engineer</title>'
          "<style>.still{display:none}@media (prefers-reduced-motion:reduce){.still{display:inline}.move{display:none}}</style>"
          f'<defs><g id="still">{still}</g>{clips}'
          f'<clipPath id="name">{re.sub(r" fill=.[^>]*?/>", "/>", still)}</clipPath>'
          '</defs>'
          f'<path d="M0 0H{W}V{H}H0z" fill="{C["navy"]}"/>'
          f'<g class="move">{moving}{sweep}{glitch}<g clip-path="url(#wipe)">{footer}{run}</g></g>'
          f'<g class="still"><use href="#still"/>{footer}</g></svg>')


# ------------------------------------------------------------ pipeline

class Text:
    """Lays out outlined text and collects the glyph definitions it needs."""

    def __init__(self):
        self.defs = {}

    def __call__(self, s, x, y, size, style="r", fill="white", anchor="start"):
        adv = [glyph(c, *STYLES[style])[0] for c in s]
        k = size / 1000
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * sum(adv) * k
        out, cx = "", 0
        for ch, a in zip(s, adv):
            if ch != " ":
                gid = f"{style}{ord(ch)}"
                self.defs[gid] = glyph(ch, *STYLES[style])[1]
                out += f'<use href="#{gid}" x="{cx}"/>'
            cx += a
        return f'<g transform="translate({x:.1f} {y}) scale({k:g})" fill="{C[fill]}">{out}</g>'


STAGES = [
    ("01", "Data ingestion", ["Data sources", "Preprocessing", "Extraction"]),
    ("02", "Knowledge & retrieval", ["Embeddings", "Vector search", "RAG"]),
    ("03", "Intelligence", ["LLM", "Reasoning", "Agent orchestration"]),
    ("04", "Engineering", ["APIs", "Backend", "Integrations"]),
    ("05", "Evaluation & operations", ["Testing", "Monitoring", "Deployment"]),
]


def pipeline():
    t = Text()
    W, H, ROW, CX = 1200, 1216, 224, 850
    o = []

    def path(d, stroke="silver", w=2.5, extra=""):
        o.append(f'<path d="{d}" fill="none" stroke="{C[stroke]}" stroke-width="{w}" {extra}/>')

    def note(s, x, y, anchor="start"):
        o.append(t(s, x, y, 20, "r", "silver", anchor))

    def bar(x, y, w, h, fill):
        o.append(slab(x, y, w, h, C[fill], "/>"))

    # Graphite carries the reading column, navy the machine. The cut follows the italic angle.
    o.append(f'<path d="M0 0H{W}V{H}H0z" fill="{C["navy"]}"/>')
    o.append(f'<path d="M0 0H{470 + H * SLANT / 2:.0f}L{470 - H * SLANT / 2:.0f} {H}H0z" fill="{C["graphite"]}"/>')
    for i, (num, name, items) in enumerate(STAGES):
        y = 48 + i * ROW
        o.append(t(num, 44, y + 50, 62, "b", "red"))
        words = name.split(" & ")
        o.append(t(words[0] + (" &" if len(words) > 1 else ""), 150, y + 28, 32, "b"))
        if len(words) > 1:
            o.append(t(words[1], 150, y + 64, 32, "b"))
        top = y + (102 if len(words) > 1 else 66)
        for k, item in enumerate(items):
            o.append(t(item, 150, top + k * 30, 23, "r", "silver"))

    # 01 Three unlike sources are cut into equal chunks.
    path("M664 44h42l16 16v48h-58zM706 44v16h16M675 74h36M675 85h36M675 96h22", "white")
    path(f"M{CX - 34} 50h68v54h-68zM{CX - 34} 68h68M{CX - 34} 86h68M{CX - 12} 50v54M{CX + 11} 50v54", "white")
    path("M974 50h66v54h-66zM974 94l21-21 17 17 10-10 18 18", "white")
    o.append(f'<circle cx="1024" cy="65" r="4.5" fill="{C["white"]}"/>')
    for s_, x in (("Documents", 693), ("Tables", CX), ("Images", 1007)):
        note(s_, x, 134, "middle")
    path(f"M693 148C693 178 {CX} 164 {CX} 194M{CX} 148V194M1007 148C1007 178 {CX} 164 {CX} 194")
    xs = [CX + (k - 3) * 52 for k in range(7)]
    path(f"M{xs[0]} 214V194H{xs[-1]}V214" + "".join(f"M{x} 194V214" for x in xs[1:-1]))
    for x in xs:
        bar(x - 20, 214, 36, 18, "amber")
    note("Chunks", xs[-1] + 36, 230)

    # 02 Chunks become points. The query keeps the nearest and drops the rest.
    pts = [(678, 352), (738, 398), (806, 338), (842, 402), (900, 352), (980, 386), (1030, 334)]
    near, q = {2, 3, 4}, (CX + 4, 366)
    for k, (x, (px, py)) in enumerate(zip(xs, pts)):
        path(f"M{x} 232C{x} 292 {px} 288 {px} {py}", "amber" if k in near else "steel", 2 if k in near else 1.5)
    o.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="62" fill="none" stroke="{C["orange"]}" stroke-width="2.5" stroke-dasharray="6 6"/>')
    for k, (px, py) in enumerate(pts):
        o.append(f'<circle cx="{px}" cy="{py}" r="7.5" fill="{C["amber" if k in near else "navy"]}" '
                 f'stroke="{C["amber" if k in near else "steel"]}" stroke-width="2.5"/>')
    path(f"M{q[0] - 8} {q[1]}h16M{q[0]} {q[1] - 8}v16", "white", 2.5)
    path(f"M{q[0] + 12} {q[1] + 10}L926 436", "silver", 1.25)
    note("Query", 932, 446)
    note("Nearest chunks", CX + 26, 484)
    note("become the context", CX + 26, 509)

    # 03 The loudest moment: the model, looping through reasoning and tools.
    path(f"M{CX} 428V548")
    o.append(f'<circle cx="{CX}" cy="596" r="50" fill="{C["red"]}"/>')
    o.append(t("LLM", CX - 1, 605, 28, "b", "white", "middle"))
    for x, label, edge, rim in ((642, "Reason", 754, CX - 51), (946, "Tools", 946, CX + 51)):
        out = 1 if edge > rim else -1
        path(f"M{x} 574h112v44h-112z", "white")
        o.append(t(label, x + 56, 603, 21, "r", "white", "middle"))
        path(f"M{rim} 587H{edge - out * 3}M{edge - out * 11} 580l{out * 8} 7 {-out * 8} 7"
             f"M{edge} 606H{rim}M{rim + out * 9} 599l{-out * 8} 7 {out * 8} 7", "orange")
    note("Loops until it can", CX + 26, 690)
    note("answer the question", CX + 26, 715)
    path(f"M{CX} 646V764")

    # 04 One contract in front, separate workers behind.
    bar(660, 764, 372, 40, "white")
    o.append(t("API", CX, 792, 25, "b", "navy", "middle"))
    for x, label in ((716, "Queue"), (CX, "Workers"), (984, "Storage")):
        path(f"M{x} 804V832M{x - 56} 832h112v44h-112zM{x} 876V904")
        o.append(t(label, x, 861, 21, "r", "white", "middle"))
    path(f"M716 904H984M{CX} 904V980H672V1086")
    path("M1040 784H1070", "silver", 2.5, 'stroke-dasharray="6 6"')
    note("Clients", 1078, 791)

    # 05 Measured against a threshold. Passing ships, failing goes back to retrieval.
    path("M664 1050H1040", "steel", 2, 'stroke-dasharray="6 6"')
    note("Threshold", 652, 1057, "end")
    path("M672 1086L722 1070 762 1078 806 1034 850 1012 894 1028 938 1066 982 1026 1030 1018", "white", 3.5, 'stroke-linejoin="round"')
    path("M1030 1018V1124M1022 1116l8 9 8-9")
    bar(956, 1130, 148, 46, "red")
    o.append(t("Deploy", 1034, 1162, 25, "b", "white", "middle"))
    back = "M946 1070C990 1092 1080 1088 1120 1088H1160V366H934"
    o.append(f'<path d="{back}" fill="none" stroke="{C["orange"]}" stroke-width="2.5" stroke-dasharray="6 6">'
             '<animate class="m" attributeName="stroke-dashoffset" from="12" to="0" dur="1.2s" repeatCount="indefinite"/></path>')
    path("M944 358l-10 8 10 8", "orange")
    o.append(f'<circle cx="938" cy="1066" r="7.5" fill="{C["navy"]}" stroke="{C["orange"]}" stroke-width="3"/>')
    note("Failures return", 1144, 962, "end")
    note("to retrieval", 1144, 987, "end")

    # Orange means motion: one request travels from context to evaluation.
    route = f"M{CX} 428V980H672V1086"
    o.append(f'<circle class="dot" r="7" fill="{C["orange"]}"><animateMotion path="{route}" dur="6s" repeatCount="indefinite" '
             'calcMode="spline" keyTimes="0;1" keySplines=".4 0 .6 1"/></circle>')

    defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(t.defs.items()))
    desc = " ".join(f"{n}. {name}: {', '.join(i)}." for n, name, i in STAGES).replace("&", "and")
    write("pipeline.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
          f'role="img" aria-labelledby="t d"><title id="t">How an AI system fits together</title><desc id="d">{desc}</desc>'
          "<style>@media (prefers-reduced-motion:reduce){.dot{display:none}}</style>"
          f'<defs>{defs}</defs>{"".join(o)}</svg>')


# ------------------------------------------------------ links, divider

def links():
    for name, fill, ink in (("Portfolio", "red", "white"), ("LinkedIn", "graphite", "white"), ("Instagram", "graphite", "white")):
        t = Text()
        w = round(sum(glyph(c, *STYLES["b"])[0] for c in name) * .021) + 56
        label = t(name, w / 2, 31, 21, "b", ink, "middle")
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in t.defs.items())
        k = 48 * SLANT
        write(f"link-{name.lower()}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 48" width="{w}" height="48" role="img" aria-label="{name}">'
              f'<defs>{defs}</defs>{slab(0, 0, round(w - k, 1), 48, C[fill], "/>")}{label}</svg>')


def divider():
    write("divider.svg",
          '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 12" width="1200" height="12" aria-hidden="true">'
          + slab(0, 0, 1010, 12, C["red"], "/>") + slab(1018, 0, 110, 12, C["orange"], "/>")
          + slab(1136, 0, 61, 12, C["amber"], "/>") + "</svg>")


# -------------------------------------------------------------- glyphs

def glyph_set():
    data = {k: {chr(c): glyph(chr(c), *v) for c in range(32, 127)} for k, v in STYLES.items()}
    path = Path(__file__).with_name("glyphs.json")
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(f"glyphs.json: {path.stat().st_size / 1024:.1f} KB")


hero()
pipeline()
links()
divider()
glyph_set()
