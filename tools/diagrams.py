"""The site's diagrams (D1 to D7): hand-written inline SVG, one partial per diagram.

build_frameworks.py puts them in the framework pages and the hub, and between the
"generated: diagram" markers of index.html, so every page shares one source.

Rules (Mission F3): every diagram is an inline <svg> with a viewBox and width 100%,
role="img", a <title> and a <desc>; every word in it is also on the page as real text
(a visually hidden list, a caption, or the copy beside it); colors come from CSS
classes that use the site's variables, so the print stylesheet turns them dark on
white; nothing moves. Diagram text uses only the words and numbers of the mission
brief, except the counts computed from the framework JSON (D3, D6).

Python 3 standard library only.
"""

from __future__ import annotations

import html
import math
import re

# Monospace advance width per em, used only to check that labels fit (the browser test checks for real).
CHAR_EM = 0.62


def _t(text: str) -> str:
    return html.escape(text, quote=False)


def _n(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Svg:
    """One <svg>: a viewBox, a title and a description, and shapes drawn with the dg-* classes."""

    def __init__(self, key: str, w: int, h: int, title: str, desc: str, cls: str = "") -> None:
        self.key, self.w, self.h, self.title, self.desc, self.cls = key, w, h, title, desc, cls
        self.parts: list[str] = []
        self.texts: list[tuple[float, float, float, float, str]] = []  # x0, y0, x1, y1, text

    def rect(self, x: float, y: float, w: float, h: float, cls: str = "dg-box", rx: float = 10) -> None:
        self.parts.append(f'<rect class="{cls}" x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="{_n(rx)}"/>')

    def circle(self, cx: float, cy: float, r: float, cls: str = "dg-box") -> None:
        self.parts.append(f'<circle class="{cls}" cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}"/>')

    def path(self, d: str, cls: str = "dg-line") -> None:
        self.parts.append(f'<path class="{cls}" d="{d}"/>')

    def head(self, x: float, y: float, angle: float, cls: str = "dg-line", size: float = 7) -> None:
        """An open arrowhead whose tip is at (x, y), pointing at angle degrees (0 = right, 90 = down)."""
        a = math.radians(angle)
        pts = []
        for side in (-1, 1):
            b = a + math.pi + side * math.radians(32)
            pts.append((x + size * math.cos(b), y + size * math.sin(b)))
        self.path(f"M {_n(pts[0][0])} {_n(pts[0][1])} L {_n(x)} {_n(y)} L {_n(pts[1][0])} {_n(pts[1][1])}", cls)

    def text(self, x: float, y: float, s: str, size: float, cls: str = "dg-label", anchor: str = "start") -> None:
        width = len(s) * CHAR_EM * size
        x0 = {"start": x, "middle": x - width / 2, "end": x - width}[anchor]
        self.texts.append((x0, y - 0.78 * size, x0 + width, y + 0.22 * size, s))
        anchor_attr = "" if anchor == "start" else f' text-anchor="{anchor}"'
        self.parts.append(f'<text class="{cls}" x="{_n(x)}" y="{_n(y)}" font-size="{_n(size)}"{anchor_attr}>{_t(s)}</text>')

    def render(self) -> str:
        k = self.key
        cls = "dg" + (" " + self.cls if self.cls else "")
        return (
            f'<svg class="{cls}" viewBox="0 0 {self.w} {self.h}" width="100%" role="img" '
            f'aria-labelledby="{k}-t {k}-d" focusable="false">\n'
            f'<title id="{k}-t">{_t(self.title)}</title>\n<desc id="{k}-d">{_t(self.desc)}</desc>\n'
            + "\n".join(self.parts) + "\n</svg>"
        )


def figure(key: str, svgs: list[Svg], items: list[str], caption: str = "", cls: str = "") -> str:
    """A <figure>: the drawing(s), the same words as a visually hidden list, and an optional caption."""
    body = "\n".join(s.render() for s in svgs)
    sr = '<ul class="sr-only">\n' + "\n".join(f"<li>{_t(i)}</li>" for i in items) + "\n</ul>"
    cap = f'\n<figcaption class="dg-cap">{_t(caption)}</figcaption>' if caption else ""
    c = "dg-fig" + (" " + cls if cls else "")
    return f'<figure class="{c}" data-diagram="{key}">\n{body}\n{sr}{cap}\n</figure>'


# ---------- D1 and D7: a flow of four numbered nodes ----------

def _flow(key: str, title: str, desc: str, nodes: list[tuple[str, str, list[str]]], accent: int,
          back: str = "") -> list[Svg]:
    """Two drawings of one flow: four in a row (720px and wider), and a 2x2 grid (narrower).

    nodes: (number, label, label split in lines for the narrow drawing). back: the label of a
    curved return arrow from the last node to the first, if any.
    """
    # Wide: four nodes left to right.
    w, h, y, nw, nh, step, x0 = 960, 84, 24, 214, 84, 240, 12
    wide = Svg(f"{key}w", w, 210 if back else 132, title, desc, "dg-wide")
    for i, (num, label, _) in enumerate(nodes):
        x = x0 + i * step
        acc = i == accent
        wide.rect(x, y, nw, nh, "dg-box dg-acc" if acc else "dg-box")
        wide.text(x + 18, y + 30, num, 14, "dg-num dg-acc-t" if acc else "dg-num")
        wide.text(x + 18, y + 60, label, 16)
        if i < len(nodes) - 1:
            ax0, ax1, ay = x + nw + 4, x + step - 4, y + nh / 2
            wide.path(f"M {_n(ax0)} {_n(ay)} H {_n(ax1)}")
            wide.head(ax1, ay, 0)
    if back:
        lx, fx = x0 + 3 * step + nw / 2, x0 + nw / 2
        top = y + nh + 4
        wide.path(f"M {_n(lx)} {_n(top)} C {_n(lx)} 200, {_n(fx)} 200, {_n(fx)} {_n(top + 2)}")
        wide.head(fx, top + 1, -90)
        mid = (lx + fx) / 2
        low = 0.125 * top + 0.75 * 200 + 0.125 * (top + 2)  # the curve's lowest point (t = 0.5)
        tw = len(back) * CHAR_EM * 15 + 24
        wide.rect(mid - tw / 2, low - 14, tw, 28, "dg-pill", 14)
        wide.text(mid, low + 5, back, 15, "dg-label", "middle")

    # Narrow: a 2x2 grid in reading order; an elbow from 02 down to 03.
    nw2, nh2, ox, gap, row2 = 148, 76, 26, 28, 124
    pos = [(ox, 10), (ox + nw2 + gap, 10), (ox, row2), (ox + nw2 + gap, row2)]
    width = ox + 2 * nw2 + gap + 8
    narrow = Svg(f"{key}n", width, 256 if back else 210, title, desc, "dg-narrow")
    for i, (num, _, lines) in enumerate(nodes):
        x, yy = pos[i]
        acc = i == accent
        narrow.rect(x, yy, nw2, nh2, "dg-box dg-acc" if acc else "dg-box")
        narrow.text(x + 14, yy + 24, num, 13, "dg-num dg-acc-t" if acc else "dg-num")
        for j, line in enumerate(lines):
            narrow.text(x + 14, yy + 46 + 18 * j, line, 14)
    cy0 = 10 + nh2 / 2
    narrow.path(f"M {_n(ox + nw2 + 4)} {_n(cy0)} H {_n(ox + nw2 + gap - 4)}")
    narrow.head(ox + nw2 + gap - 4, cy0, 0)
    bx, ax = pos[1][0] + nw2 / 2, ox + nw2 / 2
    narrow.path(f"M {_n(bx)} {_n(10 + nh2 + 4)} V 99 Q {_n(bx)} 105 {_n(bx - 6)} 105 H {_n(ax + 6)} "
                f"Q {_n(ax)} 105 {_n(ax)} 111 V {_n(row2 - 4)}")
    narrow.head(ax, row2 - 4, 90)
    cy1 = row2 + nh2 / 2
    narrow.path(f"M {_n(ox + nw2 + 4)} {_n(cy1)} H {_n(ox + nw2 + gap - 4)}")
    narrow.head(ox + nw2 + gap - 4, cy1, 0)
    if back:
        dx, by = pos[3][0] + nw2 / 2, 236
        narrow.path(f"M {_n(dx)} {_n(row2 + nh2 + 4)} V {by - 14} Q {_n(dx)} {by} {_n(dx - 14)} {by} H 26 "
                    f"Q 12 {by} 12 {by - 14} V {_n(cy0 + 14)} Q 12 {_n(cy0)} 22 {_n(cy0)}")
        narrow.head(ox - 3, cy0, 0)
        mid = (dx + 26) / 2
        tw = len(back) * CHAR_EM * 13 + 20
        narrow.rect(mid - tw / 2, by - 13, tw, 26, "dg-pill", 13)
        narrow.text(mid, by + 4.5, back, 13, "dg-label", "middle")
    return [wide, narrow]


METHOD = [("01", "Define value", ["Define value"]), ("02", "Set the gates", ["Set the gates"]),
          ("03", "Build the agents", ["Build the", "agents"]), ("04", "Measure and decide", ["Measure and", "decide"])]
METHOD_BACK = "Scale, change, or retire"
ENGAGEMENT = [("01", "Conversation", ["Conversation"]), ("02", "Assessment", ["Assessment"]),
              ("03", "Roadmap", ["Roadmap"]), ("04", "Build and measure", ["Build and", "measure"])]


def d1_method() -> str:
    desc = ("01 Define value, then 02 Set the gates, then 03 Build the agents, then 04 Measure and decide. "
            f"From 04 back to 01: {METHOD_BACK}.")
    svgs = _flow("d1", "Method flow", desc, METHOD, accent=1, back=METHOD_BACK)
    items = [f"{n} {label}" for n, label, _ in METHOD] + [f"From 04 back to 01: {METHOD_BACK}"]
    return figure("D1", svgs, items, cls="dg-flow")


def d7_engagement() -> str:
    desc = "01 Conversation, then 02 Assessment, then 03 Roadmap, then 04 Build and measure."
    svgs = _flow("d7", "Engagement path", desc, ENGAGEMENT, accent=0)
    return figure("D7", svgs, [f"{n} {label}" for n, label, _ in ENGAGEMENT], cls="dg-flow")


# ---------- D2: the five lenses around value ----------

LENSES = ("People", "Process", "Data", "Architecture", "Technology")
LENS_CAPTION = "The operations frameworks start with value, then check five lenses."


def d2_lenses(compact: bool = False, used: tuple[str, ...] = LENSES) -> str:
    """The hub's drawing, or the compact one at the top of a framework page. A lens the page
    does not use is drawn dashed and dimmed (every operations framework uses all five; a framework
    with own_lenses has no lens diagram)."""
    if compact:
        key, w, h, cx, cy, rx, ry, nw, nh, fs, r, vfs = "d2c", 340, 202, 170, 108, 110, 88, 108, 28, 13, 32, 14
    else:
        key, w, h, cx, cy, rx, ry, nw, nh, fs, r, vfs = "d2", 440, 290, 220, 160, 140, 118, 136, 36, 15, 46, 18
    on = [lens for lens in LENSES if lens in used]
    if compact and len(on) < len(LENSES):
        desc = "Value at the center, joined to the lenses this page uses: " + ", ".join(on) + "."
    else:
        desc = "Value at the center, joined to five lenses: " + ", ".join(LENSES) + "."
    s = Svg(key, w, h, "The five lenses", desc)
    spots = []
    for i, lens in enumerate(LENSES):
        a = math.radians(-90 + 72 * i)
        spots.append((lens, cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for lens, x, y in spots:
        s.path(f"M {_n(cx)} {_n(cy)} L {_n(x)} {_n(y)}", "dg-line" if lens in used else "dg-line dg-dash dg-off")
    s.circle(cx, cy, r, "dg-box dg-acc")
    s.text(cx, cy + vfs * 0.35, "Value", vfs, "dg-label dg-strong", "middle")
    for lens, x, y in spots:
        off = lens not in used
        s.rect(x - nw / 2, y - nh / 2, nw, nh, "dg-box dg-dash dg-off" if off else "dg-box", nh / 2)
        s.text(x, y + fs * 0.35, lens, fs, "dg-label dg-off" if off else "dg-label", "middle")
    items = ["Value"] + list(LENSES) if not compact else ["Value"] + on
    return figure("D2", [s], items, LENS_CAPTION, "dg-lenses-compact" if compact else "dg-lenses")


# ---------- D3: launch gate tiers ----------

TIERS = ("Tier 1 · Contained", "Tier 2 · Customer-facing", "Tier 3 · High stakes")
TIERS_CAPTION = "Size the checks to the risk."


def tier_counts(fw: dict) -> list[tuple[int, int]]:
    """(core, with AI) checks per tier. An item applies at its own tier and every higher tier.
    Core is the six lenses (Value to Technology); the rest is the AI add-on."""
    out = []
    for k in (1, 2, 3):
        core = sum(1 for lens in fw["lenses"][:6] for it in lens["items"] if int(it["stage"][1:]) <= k)
        ai = sum(1 for lens in fw["lenses"][6:] for it in lens["items"] if int(it["stage"][1:]) <= k)
        out.append((core, core + ai))
    return out


def d3_tiers(fw: dict) -> str:
    counts = tier_counts(fw)
    top = max(t for _, t in counts)
    lines = [f"{name}: {c} core checks, {t} with AI" for name, (c, t) in zip(TIERS, counts)]
    s = Svg("d3", 360, 272, "Launch readiness tiers", " ".join(line + "." for line in lines))
    for i, (name, (core, total)) in enumerate(zip(TIERS, counts)):
        y0 = 16 + 78 * i
        s.text(10, y0 + 12, name, 15)
        cw, aw = 340 * core / top, 340 * (total - core) / top
        s.rect(10, y0 + 22, cw, 22, "dg-core", 6)
        if aw:
            s.rect(10 + cw, y0 + 22, aw, 22, "dg-ai", 6)
        s.text(10, y0 + 63, f"{core} core checks, {total} with AI", 14, "dg-sub")
    s.rect(10, 251, 16, 13, "dg-core", 3)
    s.text(33, 262, "core checks", 13, "dg-sub")
    s.rect(150, 251, 16, 13, "dg-ai", 3)
    s.text(173, 262, "with AI", 13, "dg-sub")
    return figure("D3", [s], lines, TIERS_CAPTION, "dg-side")


# ---------- D4: the action ladder ----------

RUNGS = ("Read", "Draft", "Write", "Send", "Spend")
LADDER_LINE = "Human approval on every action above this line"


def d4_ladder() -> str:
    desc = ("Five ascending steps, bottom to top: Read, Draft, Write, Send, Spend. "
            f"A dashed line above Draft: {LADDER_LINE}. Draft is the recommended start.")
    s = Svg("d4", 380, 296, "The action ladder", desc)
    for i, rung in enumerate(RUNGS):
        x, y = 10 + 44 * i, 248 - 54 * i
        acc = rung == "Draft"
        s.rect(x, y, 130, 38, "dg-box dg-acc" if acc else "dg-box", 10)
        s.text(x + 16, y + 25, rung, 15, "dg-label dg-strong" if acc else "dg-label")
    s.path("M 10 186 H 370", "dg-line dg-dash")
    for j, line in enumerate(("Human approval", "on every action", "above this line")):
        s.text(244, 143 + 17 * j, line, 13, "dg-sub")
    s.text(194, 218, "recommended start", 13, "dg-acc-t")
    items = ["Read", "Draft (recommended start)", LADDER_LINE, "Write", "Send", "Spend"]
    return figure("D4", [s], items, cls="dg-side")


# ---------- D5: scorecard bands ----------

BANDS = (("0 to 10", "Not yet", 0, 10), ("11 to 17", "Fix first", 11, 17), ("18 to 24", "Build", 18, 24))
BANDS_NOTE = "A 0 on data clearance or reversibility means stop."


def d5_bands() -> str:
    desc = "One horizontal bar from 0 to 24: " + ", ".join(f"{r} {n}" for r, n, _, _ in BANDS) + "."
    s = Svg("d5", 400, 72, "Scorecard bands", desc)
    unit = 380 / 25
    for rng, name, lo, hi in BANDS:
        x0, x1 = 10 + unit * lo, 10 + unit * (hi + 1)
        acc = name == "Build"
        s.rect(x0 + 2, 28, x1 - x0 - 4, 38, "dg-box dg-acc" if acc else "dg-box", 8)
        s.text((x0 + x1) / 2, 18, rng, 14, "dg-sub", "middle")
        s.text((x0 + x1) / 2, 52.5, name, 16, "dg-label dg-strong" if acc else "dg-label", "middle")
    return figure("D5", [s], [f"{r} {n}" for r, n, _, _ in BANDS], BANDS_NOTE, "dg-side")


# ---------- D6: integration phases ----------

PHASES = ("Diligence", "Day 1", "Day 100")


def phase_blockers(fw: dict) -> list[int]:
    return [sum(1 for lens in fw["lenses"] for it in lens["items"] if it["gate"] == "Blocker" and it["stage"] == p)
            for p in PHASES]


def d6_phases(fw: dict) -> str:
    counts = phase_blockers(fw)
    items = [f"{p}: {n} blockers" for p, n in zip(PHASES, counts)]
    desc = "Diligence, then Day 1, then Day 100, with a gate marker at each phase end. " + " ".join(i + "." for i in items)
    s = Svg("d6", 420, 100, "Integration phases", desc)
    x0, span, y = 14, 128, 52
    s.circle(x0, y, 4, "dg-dot")
    for i, (p, n) in enumerate(zip(PHASES, counts)):
        a, b = x0 + span * i, x0 + span * (i + 1)
        s.path(f"M {_n(a + (6 if i == 0 else 9))} {y} H {_n(b - 11)}")
        s.head(b - 11, y, 0)
        s.path(f"M {_n(b)} {y - 8} L {_n(b + 8)} {y} L {_n(b)} {y + 8} L {_n(b - 8)} {y} Z", "dg-gate")
        s.text((a + b) / 2, 36, p, 15, "dg-label", "middle")
        s.text((a + b) / 2, 80, f"{n} blockers", 14, "dg-sub", "middle")
    return figure("D6", [s], items, cls="dg-side")


# ---------- The homepage ----------

def marker(name: str) -> tuple[str, str]:
    return f"<!-- generated: diagram {name} (tools/diagrams.py) -->", f"<!-- /generated: diagram {name} -->"


# The engagement flow (D7) and the method flow (D1) are no longer placed: the numbered steps under them said
# the same words, so a reader saw each step twice and a screen reader heard it twice. Each page shows its
# steps once, as the numbered list.
HOME: dict = {}
ABOUT: dict = {}


def fill(page: str, which: dict, label: str) -> str:
    """A hand-written page with each of its diagrams written between its markers."""
    for name, make in which.items():
        begin, end = marker(name)
        b, e = page.find(begin), page.find(end)
        if b < 0 or e < b:
            raise SystemExit(f"{label}: diagram {name} markers missing")
        page = page[: b + len(begin)] + "\n" + make() + "\n" + page[e:]
    return page


def fill_home(page: str) -> str:
    """index.html with each of its diagrams written between its markers."""
    return fill(page, HOME, "index.html")


def fill_about(page: str) -> str:
    """src/about.html with each of its diagrams written between its markers."""
    return fill(page, ABOUT, "src/about.html")


def svgs_in(page: str) -> list[str]:
    return re.findall(r"<svg\b.*?</svg>", page, re.S)
