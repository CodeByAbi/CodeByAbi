"""Draws the flat engineering workflow diagram as two self-contained SVGs.

    python workflow.py

workflow.svg reads left to right. workflow-mobile.svg stacks the same five
stages so the labels stay legible on a phone. Shapes and colours match the 3D
artwork: square = data, ring = retrieval, circle = model, frame = service,
green = passed evaluation.
"""
from design import COBALT, GREEN, INK, LINE, MID, OCHRE, PAPER, PROFILE, VERMILION, Type, svg

W, H, MIDLINE = 236, 300, 150  # every stage is drawn in this box; the flow enters and leaves at MIDLINE
STROKE = 2.5

STAGES = [
    ("1", ("Data", "Ingestion"), ("Data sources", "Extraction", "Cleaning, chunking")),
    ("2", ("Knowledge", "& Retrieval"), ("Embeddings", "Vector search", "Context for RAG")),
    ("3", ("Intelligence",), ("LLMs", "Reasoning", "Agent orchestration")),
    ("4", ("Engineering",), ("APIs", "Async processing", "Integrations")),
    ("5", ("Evaluation", "& Operations"), ("Testing", "Deployment", "Monitoring")),
]


def line(d, colour=INK, width=STROKE, dash=False):
    extra = ' stroke-dasharray="1 7" stroke-linecap="round"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}"{extra}/>'


def head(x, y, way, colour=INK, s=7):
    """Arrowhead with its tip at x, y."""
    dx, dy = {"right": (1, 0), "left": (-1, 0), "up": (0, -1), "down": (0, 1)}[way]
    bx, by = x - dx * s * 1.5, y - dy * s * 1.5
    return f'<path d="M{x} {y}L{bx - dy * s} {by + dx * s}L{bx + dy * s} {by - dx * s}Z" fill="{colour}"/>'


def rect(x, y, w, h, fill="none", stroke=INK):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{STROKE}"/>'


def dot(x, y, r, fill, stroke=None):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{STROKE}"/>' if stroke else "/>")


def boxed(t, s, x, y, w, h=38, fill="none", ink=INK, stroke=INK):
    return rect(x, y, w, h, fill, stroke) + t(s, x + w / 2, y + h / 2 + 7, 20, "bold", ink, "middle")


# ---------------------------------------------------------------- stages

def ingestion(t):
    """Unlike sources are reduced to equal chunks."""
    o = line("M10 22h26l12 12v38h-38zM36 22v12h12M18 46h22M18 56h22")
    o += line("M8 128h42v44h-42zM8 143h42M8 157h42M22 128v44M36 128v44")
    o += line("M8 228h42v44h-42zM8 262l14-14 10 9 7-6 11 10") + dot(38, 240, 3.5, INK)
    for y, name in ((54, "Documents"), (157, "Tables"), (257, "Images")):
        o += t(name, 62, y, 20)
    o += line(f"M176 47H187V250H140M130 {MIDLINE}H198M222 {MIDLINE}H{W}")
    return o + "".join(rect(198, y, 24, 24, OCHRE, OCHRE) for y in (106, 138, 170))


def retrieval(t):
    """The query keeps its nearest chunks and ignores the rest."""
    o = line(f"M0 {MIDLINE}H49M187 {MIDLINE}H{W}")
    o += f'<circle cx="118" cy="{MIDLINE}" r="66" fill="none" stroke="{COBALT}" stroke-width="9"/>'
    for x, y in ((20, 66), (22, 222), (212, 72), (206, 214), (62, 40), (178, 30)):
        o += rect(x - 6, y - 6, 12, 12, PAPER, MID)
    for x, y in ((88, 128), (150, 164), (100, 182)):
        o += rect(x - 7, y - 7, 14, 14, OCHRE, OCHRE)
    o += t("Query", 118, 24, 20, "bold", INK, "middle") + line("M118 34V138") + head(118, 142, "down")
    o += dot(118, MIDLINE, 5, INK)
    return o + t("Nearest", 130, 262, 20) + t("chunks", 130, 286, 20)


def intelligence(t):
    """The model loops through reasoning and tools until it can answer."""
    o = line(f"M0 {MIDLINE}H66M170 {MIDLINE}H{W}") + dot(118, MIDLINE, 52, VERMILION)
    o += t("LLM", 118, 160, 28, "bold", PAPER, "middle")
    o += boxed(t, "Reason", 62, 14, 112) + boxed(t, "Tools", 62, 248, 112)
    o += line("M106 100V64M130 54V90") + head(106, 56, "up") + head(130, 98, "down")
    return o + line("M106 202V238M130 246V210") + head(106, 246, "down") + head(130, 202, "up")


def engineering(t):
    """One API in front, workers behind, other systems at the edge."""
    o = line(f"M0 {MIDLINE}H26M210 {MIDLINE}H{W}")
    o += f'<path d="M30.500 90V274H205.500V90" fill="none" stroke="{INK}" stroke-width="9"/>'
    o += rect(26, 62, 184, 40, INK) + t("API", 118, 89, 20, "bold", PAPER, "middle")
    o += t("Clients", 118, 22, 20, "text", INK, "middle") + line("M118 34V52") + head(118, 60, "down") + head(118, 30, "up")
    for y, name in ((114, "Queue"), (164, "Workers"), (214, "Storage")):
        o += boxed(t, name, 60, y, 116)
    return o + line("M118 152V164M118 202V214")


def evaluation(t):
    """Runs under the threshold go back; runs over it are deployed and watched."""
    o = line("M4 84H232", MID, 2, True) + t("Threshold", 0, 72, 20, "text", MID)
    o += line(f"M0 {MIDLINE}L22 138 44 122 82 126 112 58 146 48 178 60 212 36", INK, 3)
    o += line("M212 36V176") + head(212, 186, "down")
    o += dot(44, 122, 7.5, PAPER, VERMILION) + dot(212, 36, 7.5, GREEN)
    o += boxed(t, "Deploy", 104, 186, 124, 40, GREEN, PAPER, GREEN)
    o += line("M166 226V244") + head(166, 252, "down") + boxed(t, "Monitor", 104, 252, 124, 40)
    o += line("M104 272H54", VERMILION, STROKE, True)
    return o + line("M44 134V300", VERMILION, STROKE, True)


DRAW = [ingestion, retrieval, intelligence, engineering, evaluation]


def marker(i, x, y):
    """The stage's shape, as used in the 3D artwork."""
    return [rect(x + 2, y + 2, 16, 16, OCHRE, OCHRE),
            f'<circle cx="{x + 10}" cy="{y + 10}" r="8" fill="none" stroke="{COBALT}" stroke-width="5"/>',
            dot(x + 10, y + 10, 10, VERMILION),
            f'<path d="M{x + 2.5} {y + 20}V{y + 2.5}H{x + 17.5}V{y + 20}" fill="none" stroke="{INK}" stroke-width="5"/>',
            rect(x + 2, y + 2, 16, 16, GREEN, GREEN)][i]


def finish(name, w, h, parts, t):
    desc = " ".join(f"{n}. {' '.join(title)}: {', '.join(items)}." for n, title, items in STAGES).replace("&", "and")
    desc += " Runs that fail evaluation, and problems seen in monitoring, go back to retrieval."
    markup = svg(w, h, f'<rect width="{w}" height="{h}" fill="{PAPER}"/>' + "".join(parts),
                 f'<title id="t">Engineering workflow in five stages</title><desc id="d">{desc}</desc>' + t.render_defs(),
                 ' role="img" aria-labelledby="t d"')
    path = PROFILE / "diagrams" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markup + "\n")
    print(f"diagrams/{name}: {w} x {h}, {path.stat().st_size / 1024:.0f} KB")


def desktop():
    t, parts = Type(), []
    margin, top, w, h = 50, 172, 1280, 668
    for i, (n, title, items) in enumerate(STAGES):
        x = margin + i * W
        parts.append(marker(i, x, 44) + t(n, x + 30, 61, 22, "bold", MID))
        for k, row in enumerate(title):
            parts.append(t(row, x, 106 + k * 31, 28, "head", INK, track=-12))
        parts.append(f'<g transform="translate({x} {top})">{DRAW[i](t)}</g>')
        for k, item in enumerate(items):
            parts.append(t(item, x, 572 + k * 30, 21, "text", MID))
    y, x5, x2 = top + 330, margin + 4 * W + 44, margin + W + 118
    parts.append(line(f"M{x5} {top + 300}V{y}H{x2}V{top + 234}", VERMILION, STROKE, True) + head(x2, top + 224, "up", VERMILION))
    parts.append(f'<rect x="616" y="{y - 14}" width="330" height="28" fill="{PAPER}"/>'
                 + t("Failed cases go back to retrieval", 781, y + 7, 20, "text", INK, "middle"))
    finish("workflow.svg", w, h, parts, t)


def mobile():
    t, parts = Type(), []
    k, row, w = 1.22, 420, 640
    x0, x1 = 316, 316 + W * k
    for i, (n, title, items) in enumerate(STAGES):
        y = 36 + i * row
        if i:
            parts.append(line(f"M30 {y - 24}H270", LINE, 2))
        parts.append(f'<g transform="translate(30 {y + 6}) scale(1.3)">{marker(i, 0, 0)}</g>' + t(n, 68, y + 28, 28, "bold", MID))
        for j, part in enumerate(title):
            parts.append(t(part, 30, y + 88 + j * 40, 36, "head", INK, track=-14))
        for j, item in enumerate(items):
            parts.append(t(item, 30, y + 98 + len(title) * 40 + j * 38, 26, "text", MID))
        parts.append(f'<g transform="translate({x0} {y}) scale({k})">{DRAW[i](t)}</g>')
        if i < 4:  # out on the right, back in on the left of the next stage
            a, b = y + MIDLINE * k, y + row + MIDLINE * k
            turn = y + H * k + 27
            parts.append(line(f"M{x1 - 1:.1f} {a:.1f}H{x1 + 18:.1f}V{turn:.1f}H{x0 - 18}V{b:.1f}H{x0 + 1}", INK, 3))
    y5 = 36 + 4 * row + H * k
    parts.append(head(x0 + 44 * k, y5 + 10, "down", VERMILION, 8))
    parts.append(t("Failed cases go back to stage 2", x0 + 280, y5 + 42, 23, "text", INK, "end"))
    finish("workflow-mobile.svg", w, 36 + 5 * row + 20, parts, t)


desktop()
mobile()
