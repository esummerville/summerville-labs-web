"""The playbook's diagrams (G1 to G10): inline SVG, drawn with the parts in tools/diagrams.py.

Same rules as D1 to D7: a viewBox and width 100%, role="img", a <title> and a <desc>, every word
also on the page as text (a visually hidden list or, for G1 on the overview, a visible list of
links), and nothing moves. Words and numbers are the brief's. A diagram wider than a phone screen
also has a narrow drawing (the dg-flow pair: wide from 720px, narrow below).

Their look is their own: sans-serif labels, filled nodes in the phase's color (the ph-0 to ph-4
classes set --pc on the figure, or on one node of G1), solid arrowheads, and amber for every gate
and decision. A node is dg-fill (the solid color, with dark dg-on text) or dg-box (a tint of it);
both read on the site's dark pages and on paper. Nothing is told by color alone. The smallest text
is at least 8.5pt in the PDF, where a wide drawing is 184mm across and the others 90mm.

Python 3 standard library only.
"""

from __future__ import annotations

import html
import math
import textwrap

import diagrams
from diagrams import _n

# A sans-serif letter's average width per em, for wrapping and for fits(); the browser check measures for real.
SANS_EM, BOLD_EM = 0.54, 0.58
NARROW = {"G3", "G4", "G5", "G6", "G8"}  # the drawings with one shape for every screen: half the page wide in the PDF


class Svg(diagrams.Svg):
    """The shared drawing with sans-serif widths: its own text() measures for the monospace labels of D1 to D7."""

    def text(self, x: float, y: float, s: str, size: float, cls: str = "dg-label", anchor: str = "start") -> None:
        super().text(x, y, s, size, cls, anchor)
        width = len(s) * (BOLD_EM if "dg-strong" in cls else SANS_EM) * size
        x0 = {"start": x, "middle": x - width / 2, "end": x - width}[anchor]
        self.texts[-1] = (x0, y - 0.78 * size, x0 + width, y + 0.22 * size, s)


def phases(book: dict) -> list[tuple[str, str, str, str, str]]:
    """G1's five boxes from the playbook source (src/start/playbook.json): number, name, days, gate, slug."""
    return [(str(ph["n"]), ph["name"], f"Days {ph['days'][0]} to {ph['days'][1]}", ph["gate_name"], ph["slug"])
            for ph in book["phases"]]


def _t(s: str) -> str:
    return html.escape(s, quote=False)


def wrap(s: str, size: float, width: float, em: float = SANS_EM) -> list[str]:
    return textwrap.wrap(s, max(8, int(width / (em * size))))


def lines(svg: Svg, x: float, y: float, rows: list[str], size: float, gap: float, cls: str = "dg-label",
          anchor: str = "start") -> None:
    for i, r in enumerate(rows):
        svg.text(x, y + i * gap, r, size, cls, anchor)


def diamond(svg: Svg, cx: float, cy: float, r: float, cls: str = "dg-gate") -> None:
    svg.path(f"M {_n(cx)} {_n(cy - r)} L {_n(cx + r)} {_n(cy)} L {_n(cx)} {_n(cy + r)} L {_n(cx - r)} {_n(cy)} Z", cls)


def question(svg: Svg, x: float, y: float, w: float, h: float) -> None:
    """A question in a flow: a box with pointed ends, in the gates' amber."""
    p = h / 2
    svg.path(f"M {_n(x)} {_n(y + p)} L {_n(x + p * 0.7)} {_n(y)} H {_n(x + w - p * 0.7)} L {_n(x + w)} {_n(y + p)} "
             f"L {_n(x + w - p * 0.7)} {_n(y + h)} H {_n(x + p * 0.7)} Z", "dg-gate")


def tip(svg: Svg, x: float, y: float, angle: float, size: float = 11) -> None:
    """A solid arrowhead whose tip is at (x, y), pointing at angle degrees (0 = right, 90 = down)."""
    r = math.radians(angle)
    bx, by = x - size * math.cos(r), y - size * math.sin(r)
    dx, dy = 0.5 * size * math.sin(r), -0.5 * size * math.cos(r)
    svg.path(f"M {_n(x)} {_n(y)} L {_n(bx + dx)} {_n(by + dy)} L {_n(bx - dx)} {_n(by - dy)} Z", "dg-tip")


def arrow(svg: Svg, x0: float, y0: float, x1: float, y1: float, size: float = 11) -> None:
    angle = math.degrees(math.atan2(y1 - y0, x1 - x0))
    r = math.radians(angle)
    svg.path(f"M {_n(x0)} {_n(y0)} L {_n(x1 - 0.8 * size * math.cos(r))} {_n(y1 - 0.8 * size * math.sin(r))}")
    tip(svg, x1, y1, angle, size)


def fits(svg: Svg) -> Svg:
    """Refuse a drawing whose words run outside its viewBox (the browser test checks for real)."""
    for x0, y0, x1, y1, s in svg.texts:
        if x0 < 0 or y0 < 0 or x1 > svg.w or y1 > svg.h:
            raise SystemExit(f"diagram {svg.key}: {s!r} runs outside the {svg.w}x{svg.h} viewBox")
    return svg


def fig(key: str, svgs: list[Svg], items: list[str], caption: str = "", cls: str = "", visible: str = "",
        fid: str = "") -> str:
    body = "\n".join(fits(s).render() for s in svgs)
    text = visible or ('<ul class="sr-only">\n' + "\n".join(f"<li>{_t(i)}</li>" for i in items) + "\n</ul>")
    cap = f'\n<figcaption class="dg-cap">{_t(caption)}</figcaption>' if caption else ""
    c = "dg-fig dg-start" + (" " + cls if cls else "")
    ident = f' id="{fid}"' if fid else ""
    return f'<figure class="{c}"{ident} data-diagram="{key}">\n{body}\n{text}{cap}\n</figure>'


# ---------- G1: the 90-day path ----------

G1_TITLE = "The 90-day path"


def g1_desc(phases_: list[tuple[str, str, str, str, str]]) -> str:
    return ("Five phases from left to right, each ending in a gate: " + "; ".join(
        f"{n} {name}, {days}, gate: {gate}" for n, name, days, gate, _ in phases_) + ".")


def g1(book: dict, current: str | None = None, links: bool = False) -> str:
    key = "g1"
    PHASES = phases(book)
    if len(PHASES) != 5:
        raise SystemExit("G1 draws five phases")
    G1_DESC = g1_desc(PHASES)
    wide = Svg(f"{key}w", 942, 188, G1_TITLE, G1_DESC, "dg-wide")
    for i, (n, name, days, gate, slug) in enumerate(PHASES):
        # on the overview every phase is filled; on a phase's own page only that phase is
        x, on = 3 + i * 191, current in (None, slug)
        ink = " dg-on" if on else ""
        wide.rect(x, 4, 170, 94, f"{'dg-fill' if on else 'dg-box'} ph-{n}", 3)
        cx = x + 85
        wide.text(cx, 32, n, 20, "dg-num" + ink, "middle")
        wide.text(cx, 58, name, 15.6, "dg-label dg-strong" + ink, "middle")
        wide.text(cx, 81, days, 15.5, "dg-sub" + ink, "middle")
        wide.path(f"M {_n(cx)} 100 V 113")
        diamond(wide, cx, 127, 13)
        wide.text(cx, 159, "Gate", 15.5, "dg-num", "middle")
        wide.text(cx, 180, gate, 15.5, "dg-label", "middle")
        if i < 4:
            arrow(wide, x + 172, 51, x + 189, 51)
    narrow = Svg(f"{key}n", 400, 470, G1_TITLE, G1_DESC, "dg-narrow")
    for i, (n, name, days, gate, slug) in enumerate(PHASES):
        y, on = 10 + i * 92, current in (None, slug)
        ink = " dg-on" if on else ""
        narrow.rect(4, y, 186, 70, f"{'dg-fill' if on else 'dg-box'} ph-{n}", 3)
        narrow.text(18, y + 29, f"{n}  {name}", 15.5, "dg-label dg-strong" + ink)
        narrow.text(18, y + 53, days, 14.5, "dg-sub" + ink)
        narrow.path(f"M 192 {_n(y + 35)} H 202")
        diamond(narrow, 213, y + 35, 12)
        narrow.text(233, y + 29, "Gate", 14, "dg-num")
        narrow.text(233, y + 49, gate, 14.5)
        if i < 4:
            arrow(narrow, 100, y + 72, 100, y + 91)
    items = [f"{n} {name} · {days} · Gate: {gate}" for n, name, days, gate, _ in PHASES]
    visible = ""
    if links:
        visible = '<ol class="start-g1-list">\n' + "\n".join(
            f'<li><a href="/start/{slug}/"><span class="step-n">{n}</span> {_t(name)}</a>'
            f' <span class="g1-meta">· {_t(days)} · Gate: {_t(gate)}</span></li>'
            for n, name, days, gate, slug in PHASES) + "\n</ol>"
    cls = "dg-flow dg-g1" + ("" if current is None else " dg-g1-compact")
    return fig(key, [wide, narrow], items, cls=cls, visible=visible)


# ---------- G2: pick the right tool ----------

G2_STEPS = [
    ("Can you write the right answer down in advance, and will it stay true?", "Rules or simple automation"),
    ("Does it predict a number, label, or ranking from past records?", "Predictive model"),
    ("Does it read, write, or summarize text?", "Generative assistant"),
    ("Must it act in other systems without a person approving each step?", "Agent, with approval steps"),
]
G2_LAST = "Rethink the problem"
G2_CAPTION = "Start at the top and stop at the first yes."


def g2() -> str:
    title = "Pick the right tool"
    desc = ("Four questions in order; a yes stops at a result. " + " ".join(
        f"{q} Yes: {r}." for q, r in G2_STEPS) + f" No to all four: {G2_LAST}.")
    wide = Svg("g2w", 780, 360, title, desc, "dg-wide")
    for i, (q, r) in enumerate(G2_STEPS):
        y = 4 + i * 80
        wide.rect(4, y, 446, 54, "dg-box", 3)
        rows = wrap(q, 14.5, 416)
        lines(wide, 20, y + 32 - 10 * (len(rows) - 1), rows, 14.5, 20)
        arrow(wide, 452, y + 27, 520, y + 27)
        wide.text(482, y + 19, "Yes", 13.5, "dg-num", "middle")
        wide.rect(523, y + 6, 252, 42, "dg-fill", 3)
        wide.text(539, y + 32, r, 14.5, "dg-label dg-strong dg-on")
        arrow(wide, 227, y + 56, 227, y + 78)
        wide.text(238, y + 72, "No", 13.5, "dg-num")
    wide.rect(107, 324, 240, 34, "dg-plain", 3)
    wide.text(227, 346, G2_LAST, 14.5, "dg-label dg-strong", "middle")
    narrow = Svg("g2n", 360, 640, title, desc, "dg-narrow")
    y = 4
    for q, r in G2_STEPS:
        rows = wrap(q, 14.5, 324)
        h = 18 + 19 * len(rows)
        narrow.rect(4, y, 352, h, "dg-box", 3)
        lines(narrow, 16, y + 23, rows, 14.5, 19)
        ry = y + h + 24
        arrow(narrow, 200, y + h + 2, 200, ry - 2)
        narrow.text(212, y + h + 17, "Yes", 13.5, "dg-num")
        narrow.rect(116, ry, 240, 36, "dg-fill", 3)
        narrow.text(130, ry + 23, r, 14.5, "dg-label dg-strong dg-on")
        nxt = ry + 36 + 14
        arrow(narrow, 40, y + h + 2, 40, nxt - 2)
        narrow.text(52, y + h + 17, "No", 13.5, "dg-num")
        y = nxt
    narrow.rect(4, y, 200, 36, "dg-plain", 3)
    narrow.text(16, y + 23, G2_LAST, 14.5, "dg-label dg-strong")
    narrow.h = int(y + 40)
    items = [f"{i + 1}. {q} Yes: {r}." for i, (q, r) in enumerate(G2_STEPS)] + [f"No to all four: {G2_LAST}."]
    return fig("g2", [wide, narrow], items, G2_CAPTION, "dg-flow")


# ---------- G3: value and feasibility ----------

def g3() -> str:
    quads = [("Fix the blockers first", 0, 0), ("Start here", 1, 0), ("Skip", 0, 1), ("Quick win if cheap", 1, 1)]
    desc = ("A two by two grid. Across: Feasibility today. Up: Business value. High value and high feasibility: "
            "Start here. High value, low feasibility: Fix the blockers first. Low value, high feasibility: "
            "Quick win if cheap. Low value and low feasibility: Skip.")
    s = Svg("g3", 400, 340, "Value and feasibility", desc, "dg-square")
    x0, y0, cw, ch = 46, 4, 175, 138
    for label, cx, cy in quads:
        x, y = x0 + cx * cw, y0 + cy * ch
        on = label == "Start here"
        s.rect(x + 3, y + 3, cw - 6, ch - 6, "dg-fill" if on else "dg-box", 3)
        rows = wrap(label, 16, cw - 30, BOLD_EM)
        lines(s, x + cw / 2, y + ch / 2 + 5 - 10 * (len(rows) - 1), rows, 18 if on else 16, 20,
              "dg-label dg-strong dg-on" if on else "dg-label dg-strong", "middle")
    arrow(s, x0, y0 + 2 * ch + 14, x0 + 2 * cw, y0 + 2 * ch + 14)
    s.text(x0 + cw, y0 + 2 * ch + 40, "Feasibility today", 15, "dg-label", "middle")
    arrow(s, x0 - 14, y0 + 2 * ch, x0 - 14, y0)
    s.parts.append(f'<text class="dg-label" x="0" y="0" font-size="15" text-anchor="middle" '
                   f'transform="translate(19 {_n(y0 + ch)}) rotate(-90)">Business value</text>')
    items = ["Across: Feasibility today. Up: Business value.", "Top right: Start here.", "Top left: Fix the blockers first.",
             "Bottom right: Quick win if cheap.", "Bottom left: Skip."]
    return fig("g3", [s], items, cls="dg-g-narrow")


# ---------- G4: readiness ----------

# The worked example's scores (Phase 0 in playbook.json). build_start.py stops if the two differ.
G4_BARS = [("Leadership", 4), ("Data", 3), ("Culture", 3), ("Technology", 3), ("Governance", 2)]
G4_CAPTION = "Example scores. Fix the lowest bar first."


def g4() -> str:
    low = min(v for _, v in G4_BARS)
    desc = ("Example readiness scores out of 5: " + ", ".join(f"{n} {v}" for n, v in G4_BARS)
            + f". A line at {low} is labeled Overall readiness: {low}, the lowest score.")
    s = Svg("g4", 400, 252, "Readiness", desc, "dg-square")
    x0, unit, top, step = 100, 54, 28, 37
    for i in range(6):
        x = x0 + i * unit
        s.text(x, 16, str(i), 14.5, "dg-num", "middle")
        s.path(f"M {_n(x)} 22 V {_n(top + 5 * step)}", "dg-grid")
    for i, (name, v) in enumerate(G4_BARS):
        y = top + i * step
        s.text(x0 - 10, y + 22, name, 14.5, "dg-label", "end")
        s.rect(x0, y + 5, v * unit, 25, "dg-low" if v == low else "dg-fill", 2)
        s.text(x0 + v * unit - 10, y + 23, str(v), 14.5, "dg-num dg-on", "end")
    xr = x0 + low * unit
    s.path(f"M {_n(xr)} 22 V {_n(top + 5 * step + 8)}", "dg-mark dg-dash")
    s.text(xr, top + 5 * step + 28, f"Overall readiness: {low}", 15, "dg-label dg-strong", "middle")
    items = [f"{n}: {v} out of 5" for n, v in G4_BARS] + [f"A line at {low}: Overall readiness: {low}."]
    return fig("g4", [s], items, G4_CAPTION, "dg-g-narrow")


# ---------- G5: risk tier ----------

G5_X = ["Minor", "Moderate", "Major", "Severe"]
G5_Y = ["Rare", "Unlikely", "Likely", "Frequent"]
G5_LINE = "Decisions about people or regulated data start at High"


def g5_level(likely: int, bad: int) -> str:
    score = likely + bad
    return "Low" if score <= 1 else "Medium" if score <= 3 else "High" if score == 4 else "Critical"


def g5() -> str:
    desc = ("A 4 by 4 grid. Across: How bad a wrong outcome is (Minor, Moderate, Major, Severe). Up: How likely "
            "(Rare, Unlikely, Likely, Frequent). The cells rise from Low at the bottom left through Medium and "
            "High to Critical at the top right. A dashed line: " + G5_LINE + ".")
    s = Svg("g5", 400, 352, "Risk tier", desc, "dg-square")
    x0, y0, cw, ch = 92, 4, 76, 56
    shade = {"Low": "dg-t1", "Medium": "dg-t2", "High": "dg-fill", "Critical": "dg-low"}
    for row, likely in enumerate(reversed(range(4))):
        y = y0 + row * ch
        s.text(x0 - 8, y + ch / 2 + 5, G5_Y[likely], 14, "dg-label", "end")
        for bad in range(4):
            x = x0 + bad * cw
            lvl = g5_level(likely, bad)
            s.rect(x + 2, y + 2, cw - 4, ch - 4, shade[lvl], 3)
            s.text(x + cw / 2, y + ch / 2 + 5, lvl, 14, "dg-label dg-strong" + (" dg-on" if lvl in ("High", "Critical") else ""), "middle")
    for bad in range(4):
        s.text(x0 + bad * cw + cw / 2, y0 + 4 * ch + 19, G5_X[bad], 14, "dg-label", "middle")
    s.text(x0 + 2 * cw, y0 + 4 * ch + 44, "How bad a wrong outcome is", 14.5, "dg-label dg-strong", "middle")
    s.parts.append(f'<text class="dg-label dg-strong" x="0" y="0" font-size="14.5" text-anchor="middle" '
                   f'transform="translate(15 {_n(y0 + 2 * ch)}) rotate(-90)">How likely</text>')
    # The High boundary: the cells with likely + bad >= 4, a staircase from the top left to the bottom right.
    pts = []
    for bad in range(4):
        need = max(0, 4 - bad)  # the lowest likelihood index that reaches High in this column
        top_row = 3 - need  # rows count from the top
        y = y0 + (top_row + 1) * ch if need <= 3 else y0
        pts.append((x0 + bad * cw, y))
        pts.append((x0 + (bad + 1) * cw, y))
    d = "M " + " L ".join(f"{_n(x)} {_n(y)}" for x, y in pts)
    s.path(d, "dg-mark dg-dash")
    s.path(f"M 4 {_n(y0 + 4 * ch + 72)} H 44", "dg-mark dg-dash")
    lines(s, 54, y0 + 4 * ch + 77, wrap(G5_LINE, 14, 340), 14, 19)
    s.h = int(y0 + 4 * ch + 77 + 19 * (len(wrap(G5_LINE, 14, 340)) - 1) + 8)
    items = ["Across: How bad a wrong outcome is: Minor, Moderate, Major, Severe.",
             "Up: How likely: Rare, Unlikely, Likely, Frequent."]
    for likely in reversed(range(4)):
        items.append(f"{G5_Y[likely]}: " + ", ".join(f"{G5_X[b]} {g5_level(likely, b)}" for b in range(4)) + ".")
    items.append(f"Dashed line: {G5_LINE}.")
    return fig("g5", [s], items, cls="dg-g-narrow")


# ---------- G6: human review ----------

def g6() -> str:
    desc = ("AI output goes to a question: Confident and low stakes? Yes: Goes ahead, logged. No: A person reviews, "
            "then a second question: Unsure or high stakes? Then: Escalate to an expert. Under every path: "
            "Every decision logged.")
    s = Svg("g6", 400, 372, "Human review", desc, "dg-square")
    s.rect(110, 4, 180, 36, "dg-fill", 3)
    s.text(200, 27, "AI output", 15, "dg-label dg-strong dg-on", "middle")
    arrow(s, 200, 42, 200, 62)
    question(s, 70, 64, 260, 42)
    s.text(200, 90, "Confident and low stakes?", 14.5, "dg-label dg-strong dg-on", "middle")
    arrow(s, 138, 108, 96, 144)
    s.text(102, 125, "Yes", 14, "dg-num", "end")
    arrow(s, 262, 108, 304, 144)
    s.text(299, 125, "No", 14, "dg-num")
    s.rect(4, 146, 184, 38, "dg-box", 3)
    s.text(96, 170, "Goes ahead, logged", 14.5, "dg-label", "middle")
    s.rect(212, 146, 184, 38, "dg-box", 3)
    s.text(304, 170, "A person reviews", 14.5, "dg-label", "middle")
    arrow(s, 304, 186, 304, 206)
    question(s, 196, 208, 202, 42)
    s.text(297, 234, "Unsure or high stakes?", 14, "dg-label dg-strong dg-on", "middle")
    arrow(s, 304, 252, 304, 272)
    s.rect(212, 274, 184, 38, "dg-box", 3)
    s.text(304, 298, "Escalate to an expert", 14.5, "dg-label", "middle")
    arrow(s, 96, 186, 96, 330)
    arrow(s, 304, 314, 304, 330)
    s.rect(4, 332, 392, 36, "dg-fill", 3)
    s.text(200, 355, "Every decision logged", 15, "dg-label dg-strong dg-on", "middle")
    items = ["AI output.", "Confident and low stakes? Yes: Goes ahead, logged.", "No: A person reviews.",
             "Then: Unsure or high stakes? Escalate to an expert.", "Under every path: Every decision logged."]
    return fig("g6", [s], items, cls="dg-g-narrow")


# ---------- G7: four ways to deliver it ----------

G7_STEPS = ["AI in tools you already use", "Automation with an AI step",
            "Assistant that answers from your documents", "Agent with approval steps"]
G7_ARROW = "More integration, cost, and risk"
G7_TITLE = "Four ways to deliver it"  # the Build page sends readers to the diagram by this name, so it shows as the caption


def g7() -> str:
    desc = (f"{G7_TITLE}, rising from left to right: " + ", ".join(G7_STEPS)
            + f". An arrow under them: {G7_ARROW}.")
    shade = ["dg-t1", "dg-t2", "dg-t3", "dg-fill"]  # deeper as the work grows
    wide = Svg("g7w", 880, 234, G7_TITLE, desc, "dg-wide")
    for i, label in enumerate(G7_STEPS):
        x, h = 4 + i * 219, 84 + i * 32
        y, ink = 184 - h, " dg-on" if i == 3 else ""
        wide.rect(x, y, 215, h, shade[i], 3)
        wide.text(x + 14, y + 28, str(i + 1), 18, "dg-num" + ink)
        lines(wide, x + 14, y + 52, wrap(label, 15, 190, BOLD_EM), 15, 19, "dg-label dg-strong" + ink)
    arrow(wide, 4, 202, 876, 202)
    wide.text(440, 226, G7_ARROW, 15, "dg-label", "middle")
    narrow = Svg("g7n", 360, 370, G7_TITLE, desc, "dg-narrow")
    for i, label in enumerate(G7_STEPS):
        x, y, ink = 40 + i * 20, 4 + i * 82, " dg-on" if i == 3 else ""
        narrow.rect(x, y, 316 - i * 20, 74, shade[i], 3)
        narrow.text(x + 12, y + 23, str(i + 1), 15, "dg-num" + ink)
        lines(narrow, x + 12, y + 44, wrap(label, 14.5, 296 - i * 20, BOLD_EM), 14.5, 19, "dg-label dg-strong" + ink)
    arrow(narrow, 18, 4, 18, 332)
    narrow.text(4, 358, G7_ARROW, 14.5, "dg-label")
    items = [f"{i + 1}. {label}" for i, label in enumerate(G7_STEPS)] + [f"Arrow: {G7_ARROW}."]
    return fig("g7", [wide, narrow], items, G7_TITLE + ".", "dg-flow", fid="four-ways")  # the Build page links here


# ---------- G8: fix it cheapest first ----------

G8_STEPS = [("1", "Better instructions"), ("2", "Better source material"), ("3", "A different model (rarely needed)")]
G8_CAPTION = "Most fixes happen on step 1 or 2."


def g8() -> str:
    desc = "Three rising steps: " + ", ".join(f"{n} {s}" for n, s in G8_STEPS) + "."
    shade = ["dg-fill", "dg-t3", "dg-t1"]
    s = Svg("g8", 400, 214, "Fix it cheapest first", desc, "dg-square")
    for i, (n, label) in enumerate(G8_STEPS):
        x, h = 3 + i * 133, 52 + i * 46
        y = 148 - h
        s.rect(x, y, 128, h, shade[i], 3)
        s.text(x + 14, y + 32, n, 22, "dg-num dg-on" if i == 0 else "dg-num")
        lines(s, x + 64, 168, wrap(label, 14.5, 130, BOLD_EM), 14.5, 18, "dg-label dg-strong", "middle")
    items = [f"{n} {label}" for n, label in G8_STEPS]
    return fig("g8", [s], items, G8_CAPTION, "dg-g-narrow")


# ---------- G9: the Day 90 decision ----------

G9 = [("Scale", "it met its targets. Fund the rollout and the running cost."),
      ("Pause", "there's a fixable gap. Name the fix and a date."),
      ("Stop", "it won't pay off. Record why and free the budget.")]


def g9() -> str:
    desc = "The Day 90 decision has three branches: " + " ".join(f"{k}: {v}" for k, v in G9)
    wide = Svg("g9w", 760, 196, "The Day 90 decision", desc, "dg-wide")
    diamond(wide, 88, 98, 84)
    wide.text(88, 95, "Day 90", 17, "dg-label dg-strong dg-on", "middle")
    wide.text(88, 115, "decision", 15, "dg-label dg-on", "middle")
    for i, (k, v) in enumerate(G9):
        y = 4 + i * 66
        arrow(wide, 174, 98, 246, y + 28)
        wide.rect(249, y, 507, 56, "dg-box", 3)
        wide.text(265, y + 23, k + ":", 16, "dg-label dg-strong")
        lines(wide, 265, y + 44, wrap(v, 14.5, 480), 14.5, 18)
    narrow = Svg("g9n", 360, 410, "The Day 90 decision", desc, "dg-narrow")
    question(narrow, 84, 4, 192, 48)
    narrow.text(180, 33, "Day 90 decision", 15, "dg-label dg-strong dg-on", "middle")
    for i, (k, v) in enumerate(G9):
        y = 84 + i * 108
        if i == 0:
            narrow.path(f"M 84 28 H 26 V {_n(y + 45)} H 40")
        else:
            narrow.path(f"M 26 {_n(y - 63)} V {_n(y + 45)} H 40")
        tip(narrow, 48, y + 45, 0)
        narrow.rect(50, y, 306, 92, "dg-box", 3)
        narrow.text(64, y + 27, k + ":", 15.5, "dg-label dg-strong")
        lines(narrow, 64, y + 50, wrap(v, 14.5, 280), 14.5, 19)
    items = [f"{k}: {v}" for k, v in G9]
    return fig("g9", [wide, narrow], items, cls="dg-flow")


# ---------- G10: your first automation ----------

G10_TITLE = "Your first automation"
G10_FLOW = ["Trigger", "Read the input", "AI drafts"]
G10_ASK = "Person approves?"
G10_YES = ["Action", "Log"]
G10_NO = "Edit or handle by hand"
G10_BAR = "Spending cap and error alert on every account"
G10_DESC = ("Left to right: " + ", ".join(G10_FLOW) + f", then a question: {G10_ASK} Yes: {G10_YES[0]}, then "
            f"{G10_YES[1]}. No: {G10_NO}. A bar under all paths: {G10_BAR}.")


def g10() -> str:
    wide = Svg("g10w", 880, 290, G10_TITLE, G10_DESC, "dg-wide")
    cy = 78
    xs = [(4, 106), (142, 140), (314, 112)]
    for i, ((x, w), label) in enumerate(zip(xs, G10_FLOW)):
        wide.rect(x, cy - 25, w, 50, "dg-box", 3)
        wide.text(x + w / 2, cy + 5, label, 15, "dg-label dg-strong", "middle")
        nxt = xs[i + 1][0] if i < 2 else 456
        arrow(wide, x + w + 2, cy, nxt - 2, cy)
    diamond(wide, 528, cy, 72)
    wide.text(528, cy - 4, "Person", 15, "dg-label dg-strong dg-on", "middle")
    wide.text(528, cy + 16, "approves?", 15, "dg-label dg-strong dg-on", "middle")
    arrow(wide, 602, cy, 656, cy)
    wide.text(625, cy - 10, "Yes", 14.5, "dg-num", "middle")
    wide.rect(659, cy - 25, 96, 50, "dg-fill", 3)
    wide.text(707, cy + 5, G10_YES[0], 15, "dg-label dg-strong dg-on", "middle")
    arrow(wide, 757, cy, 786, cy)
    wide.rect(789, cy - 25, 87, 50, "dg-fill", 3)
    wide.text(832, cy + 5, G10_YES[1], 15, "dg-label dg-strong dg-on", "middle")
    arrow(wide, 528, 152, 528, 188)
    wide.text(540, 174, "No", 14.5, "dg-num")
    wide.rect(428, 190, 200, 42, "dg-box", 3)
    wide.text(528, 216, G10_NO, 15, "dg-label", "middle")
    wide.rect(4, 248, 872, 38, "dg-plain", 3)
    wide.text(440, 272, G10_BAR, 15, "dg-label dg-strong", "middle")
    narrow = Svg("g10n", 360, 528, G10_TITLE, G10_DESC, "dg-narrow")
    y = 6
    for label in G10_FLOW:
        narrow.rect(14, y, 180, 42, "dg-box", 3)
        narrow.text(104, y + 26, label, 14.5, "dg-label dg-strong", "middle")
        arrow(narrow, 104, y + 44, 104, y + 64)
        y += 66
    cy = y + 62
    diamond(narrow, 104, cy, 62)
    narrow.text(104, cy - 3, "Person", 14, "dg-label dg-strong dg-on", "middle")
    narrow.text(104, cy + 15, "approves?", 14, "dg-label dg-strong dg-on", "middle")
    arrow(narrow, 168, cy, 212, cy)
    narrow.text(187, cy - 9, "No", 14, "dg-num", "middle")
    narrow.rect(215, cy - 27, 141, 54, "dg-box", 3)
    narrow.text(285, cy - 4, "Edit or handle", 14.5, "dg-label", "middle")
    narrow.text(285, cy + 15, "by hand", 14.5, "dg-label", "middle")
    arrow(narrow, 104, cy + 64, 104, cy + 92)
    narrow.text(116, cy + 82, "Yes", 14, "dg-num")
    y = cy + 94
    for i, label in enumerate(G10_YES):
        narrow.rect(14, y, 180, 42, "dg-fill", 3)
        narrow.text(104, y + 26, label, 14.5, "dg-label dg-strong dg-on", "middle")
        if i == 0:
            arrow(narrow, 104, y + 44, 104, y + 64)
        y += 66
    y -= 8
    narrow.rect(4, y, 352, 58, "dg-plain", 3)
    narrow.text(180, y + 25, "Spending cap and error alert", 14.5, "dg-label dg-strong", "middle")
    narrow.text(180, y + 45, "on every account", 14.5, "dg-label dg-strong", "middle")
    narrow.h = int(y + 62)
    items = [f"{i + 1}. {s}." for i, s in enumerate(G10_FLOW)] + [
        f"4. {G10_ASK} Yes: {G10_YES[0]}, then {G10_YES[1]}. No: {G10_NO}.",
        f"Under every path: {G10_BAR}."]
    return fig("g10", [wide, narrow], items, cls="dg-flow")


MAKERS = {"G2": g2, "G3": g3, "G4": g4, "G5": g5, "G6": g6, "G7": g7, "G8": g8, "G9": g9, "G10": g10}


def get(key: str, tone: str) -> str:
    """One diagram, in its phase's color (tone: ph-0 to ph-4)."""
    if key not in MAKERS:
        raise SystemExit(f"unknown playbook diagram {key!r}")
    return MAKERS[key]().replace('class="dg-fig dg-start', f'class="dg-fig dg-start {tone}', 1)
