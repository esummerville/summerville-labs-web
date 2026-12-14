"""The playbook's diagrams (G1 to G10): inline SVG in the site's diagram language (tools/diagrams.py).

Same rules as D1 to D7: a viewBox and width 100%, role="img", a <title> and a <desc>, every word
also on the page as text (a visually hidden list or, for G1 on the overview, a visible list of
links), colors from the dg-* classes so print turns them dark on white, one amber accent, nothing
moves. Words and numbers are the brief's. A diagram wider than a phone screen also has a narrow
drawing (the dg-flow pair: wide from 720px, narrow below).

Python 3 standard library only.
"""

from __future__ import annotations

import html
import textwrap

from diagrams import CHAR_EM, Svg, _n

def phases(book: dict) -> list[tuple[str, str, str, str, str]]:
    """G1's five boxes from the playbook source (src/start/playbook.json): number, name, days, gate, slug."""
    return [(str(ph["n"]), ph["name"], f"Days {ph['days'][0]} to {ph['days'][1]}", ph["gate_name"], ph["slug"])
            for ph in book["phases"]]


def _t(s: str) -> str:
    return html.escape(s, quote=False)


def wrap(s: str, size: float, width: float) -> list[str]:
    return textwrap.wrap(s, max(8, int(width / (CHAR_EM * size))))


def lines(svg: Svg, x: float, y: float, rows: list[str], size: float, gap: float, cls: str = "dg-label",
          anchor: str = "start") -> None:
    for i, r in enumerate(rows):
        svg.text(x, y + i * gap, r, size, cls, anchor)


def diamond(svg: Svg, cx: float, cy: float, r: float, cls: str = "dg-gate") -> None:
    svg.path(f"M {_n(cx)} {_n(cy - r)} L {_n(cx + r)} {_n(cy)} L {_n(cx)} {_n(cy + r)} L {_n(cx - r)} {_n(cy)} Z", cls)


def arrow(svg: Svg, x0: float, y0: float, x1: float, y1: float, cls: str = "dg-line") -> None:
    svg.path(f"M {_n(x0)} {_n(y0)} L {_n(x1)} {_n(y1)}", cls)
    import math
    svg.head(x1, y1, math.degrees(math.atan2(y1 - y0, x1 - x0)), cls)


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
    wide = Svg(f"{key}w", 1000, 196, G1_TITLE, G1_DESC, "dg-wide")
    for i, (n, name, days, gate, slug) in enumerate(PHASES):
        x, acc = 10 + i * 198, slug == current
        wide.rect(x, 10, 178, 86, "dg-box dg-acc" if acc else "dg-box", 2)
        wide.text(x + 16, 36, n, 14, "dg-num dg-acc-t" if acc else "dg-num")
        wide.text(x + 16, 62, name, 15, "dg-label dg-strong")
        wide.text(x + 16, 84, days, 12, "dg-sub")
        cx = x + 89
        wide.path(f"M {_n(cx)} 98 V 114")
        diamond(wide, cx, 126, 11)
        wide.text(cx, 158, "Gate", 11, "dg-num", "middle")
        wide.text(cx, 178, gate, 12, "dg-label", "middle")
        if i < 4:
            arrow(wide, x + 181, 53, x + 195, 53)
    narrow = Svg(f"{key}n", 400, 470, G1_TITLE, G1_DESC, "dg-narrow")
    for i, (n, name, days, gate, slug) in enumerate(PHASES):
        y, acc = 10 + i * 92, slug == current
        narrow.rect(10, y, 180, 70, "dg-box dg-acc" if acc else "dg-box", 2)
        narrow.text(24, y + 24, f"{n}  {name}", 14, "dg-label dg-strong")
        narrow.text(24, y + 50, days, 12, "dg-sub")
        narrow.path(f"M 192 {_n(y + 35)} H 204")
        diamond(narrow, 216, y + 35, 10)
        narrow.text(234, y + 30, "Gate", 11, "dg-num")
        narrow.text(234, y + 48, gate, 12)
        if i < 4:
            arrow(narrow, 100, y + 73, 100, y + 89)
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
    wide = Svg("g2w", 780, 470, title, desc, "dg-wide")
    for i, (q, r) in enumerate(G2_STEPS):
        y = 10 + i * 104
        wide.rect(10, y, 440, 66, "dg-box", 2)
        lines(wide, 26, y + 28, wrap(q, 14, 410), 14, 20)
        arrow(wide, 452, y + 33, 520, y + 33)
        wide.text(486, y + 26, "Yes", 12, "dg-num", "middle")
        wide.rect(524, y + 12, 246, 42, "dg-box dg-acc" if i == 0 else "dg-box", 2)
        wide.text(540, y + 38, r, 14, "dg-label dg-strong")
        arrow(wide, 230, y + 68, 230, y + 102 if i < 3 else y + 102)
        wide.text(240, y + 90, "No", 12, "dg-num")
    wide.rect(110, 426, 240, 38, "dg-box", 2)
    wide.text(230, 450, G2_LAST, 14, "dg-label dg-strong", "middle")
    narrow = Svg("g2n", 360, 640, title, desc, "dg-narrow")
    y = 6
    for i, (q, r) in enumerate(G2_STEPS):
        rows = wrap(q, 13, 316)
        h = 18 + 18 * len(rows)
        narrow.rect(10, y, 340, h, "dg-box", 2)
        lines(narrow, 22, y + 22, rows, 13, 18)
        ry = y + h + 14
        arrow(narrow, 200, y + h + 2, 200, ry - 2)
        narrow.text(210, y + h + 12, "Yes", 11, "dg-num")
        narrow.rect(150, ry, 200, 34, "dg-box dg-acc" if i == 0 else "dg-box", 2)
        narrow.text(160, ry + 22, r, 12, "dg-label dg-strong")
        nxt = ry + 34 + 14
        arrow(narrow, 40, y + h + 2, 40, nxt - 2)
        narrow.text(50, y + h + 12, "No", 11, "dg-num")
        y = nxt
    narrow.rect(10, y, 200, 34, "dg-box", 2)
    narrow.text(22, y + 22, G2_LAST, 13, "dg-label dg-strong")
    narrow.h = int(y + 40)
    items = [f"{i + 1}. {q} Yes: {r}." for i, (q, r) in enumerate(G2_STEPS)] + [f"No to all four: {G2_LAST}."]
    return fig("g2", [wide, narrow], items, G2_CAPTION, "dg-flow")


# ---------- G3: value and feasibility ----------

def g3() -> str:
    quads = [("Fix the blockers first", 0, 0), ("Start here", 1, 0), ("Skip", 0, 1), ("Quick win if cheap", 1, 1)]
    desc = ("A two by two grid. Across: Feasibility today. Up: Business value. High value and high feasibility: "
            "Start here. High value, low feasibility: Fix the blockers first. Low value, high feasibility: "
            "Quick win if cheap. Low value and low feasibility: Skip.")
    s = Svg("g3", 460, 400, "Value and feasibility", desc, "dg-square")
    x0, y0, cw, ch = 60, 10, 190, 150
    for label, cx, cy in quads:
        x, y = x0 + cx * cw, y0 + cy * ch
        acc = label == "Start here"
        s.rect(x + 3, y + 3, cw - 6, ch - 6, "dg-box dg-acc" if acc else "dg-box", 2)
        rows = wrap(label, 15, cw - 30)
        lines(s, x + cw / 2, y + ch / 2 + 5 - 10 * (len(rows) - 1), rows, 15,
              20, "dg-label dg-strong dg-acc-t" if acc else "dg-label dg-strong", "middle")
    arrow(s, x0, y0 + 2 * ch + 14, x0 + 2 * cw, y0 + 2 * ch + 14)
    s.text(x0 + cw, y0 + 2 * ch + 40, "Feasibility today", 14, "dg-label", "middle")
    arrow(s, x0 - 14, y0 + 2 * ch, x0 - 14, y0)
    s.parts.append(f'<text class="dg-label" x="0" y="0" font-size="14" text-anchor="middle" '
                   f'transform="translate(28 {_n(y0 + ch)}) rotate(-90)">Business value</text>')
    items = ["Across: Feasibility today. Up: Business value.", "Top right: Start here.", "Top left: Fix the blockers first.",
             "Bottom right: Quick win if cheap.", "Bottom left: Skip."]
    return fig("g3", [s], items, cls="dg-g-narrow")


# ---------- G4: readiness ----------

G4_BARS = [("Leadership", 4), ("Data", 2), ("Culture", 3), ("Technology", 4), ("Governance", 3)]
G4_CAPTION = "Example scores. Fix the lowest bar first."


def g4() -> str:
    desc = ("Example readiness scores out of 5: " + ", ".join(f"{n} {v}" for n, v in G4_BARS)
            + ". A line at 2 is labeled Your readiness: the lowest score.")
    s = Svg("g4", 480, 290, "Readiness", desc, "dg-square")
    x0, unit, top = 116, 66, 40
    low = min(v for _, v in G4_BARS)
    for i in range(6):
        x = x0 + i * unit
        s.text(x, 28, str(i), 12, "dg-num", "middle")
        s.path(f"M {_n(x)} 34 V {_n(top + 5 * 42)}", "dg-line dg-off")
    for i, (name, v) in enumerate(G4_BARS):
        y = top + i * 42
        s.text(x0 - 12, y + 22, name, 14, "dg-label", "end")
        s.rect(x0, y + 6, v * unit, 24, "dg-box dg-acc" if v == low else "dg-box", 2)
        s.text(x0 + v * unit + 10, y + 23, str(v), 13, "dg-num dg-acc-t" if v == low else "dg-num")
    xr = x0 + low * unit
    s.path(f"M {_n(xr)} 34 V {_n(top + 5 * 42 + 8)}", "dg-line dg-dash dg-mark")
    s.text(xr, top + 5 * 42 + 30, "Your readiness", 13, "dg-label dg-strong dg-acc-t", "middle")
    items = [f"{n}: {v} out of 5" for n, v in G4_BARS] + ["A line at 2: Your readiness."]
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
    s = Svg("g5", 470, 420, "Risk tier", desc, "dg-square")
    x0, y0, cw, ch = 94, 30, 92, 62
    shade = {"Low": "dg-h1", "Medium": "dg-h2", "High": "dg-h3", "Critical": "dg-h4"}
    for row, likely in enumerate(reversed(range(4))):
        y = y0 + row * ch
        s.text(x0 - 10, y + ch / 2 + 5, G5_Y[likely], 13, "dg-label", "end")
        for bad in range(4):
            x = x0 + bad * cw
            lvl = g5_level(likely, bad)
            s.rect(x + 2, y + 2, cw - 4, ch - 4, f"dg-box {shade[lvl]}", 2)
            s.text(x + cw / 2, y + ch / 2 + 5, lvl, 13, "dg-label dg-strong", "middle")
    for bad in range(4):
        s.text(x0 + bad * cw + cw / 2, y0 + 4 * ch + 20, G5_X[bad], 13, "dg-label", "middle")
    s.text(x0 + 2 * cw, y0 + 4 * ch + 44, "How bad a wrong outcome is", 13, "dg-label dg-strong", "middle")
    s.parts.append(f'<text class="dg-label dg-strong" x="0" y="0" font-size="13" text-anchor="middle" '
                   f'transform="translate(16 {_n(y0 + 2 * ch)}) rotate(-90)">How likely</text>')
    # The High boundary: the cells with likely + bad >= 4, a staircase from the top left to the bottom right.
    pts = []
    for bad in range(4):
        need = max(0, 4 - bad)  # the lowest likelihood index that reaches High in this column
        top_row = 3 - need  # rows count from the top
        y = y0 + (top_row + 1) * ch if need <= 3 else y0
        pts.append((x0 + bad * cw, y))
        pts.append((x0 + (bad + 1) * cw, y))
    d = "M " + " L ".join(f"{_n(x)} {_n(y)}" for x, y in pts)
    s.path(d, "dg-line dg-dash dg-mark")
    s.path(f"M {_n(x0)} {_n(y0 + 4 * ch + 62)} H {_n(x0 + 30)}", "dg-line dg-dash dg-mark")
    rows = wrap(G5_LINE, 12, 330)
    lines(s, x0 + 38, y0 + 4 * ch + 66, rows, 12, 16)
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
    s = Svg("g6", 440, 420, "Human review", desc, "dg-square")
    s.rect(140, 10, 160, 38, "dg-box", 2)
    s.text(220, 34, "AI output", 14, "dg-label dg-strong", "middle")
    arrow(s, 220, 50, 220, 74)
    s.rect(100, 76, 240, 40, "dg-box dg-acc", 2)
    s.text(220, 101, "Confident and low stakes?", 14, "dg-label dg-strong", "middle")
    arrow(s, 160, 118, 100, 156)
    s.text(110, 140, "Yes", 12, "dg-num", "end")
    arrow(s, 280, 118, 340, 156)
    s.text(330, 140, "No", 12, "dg-num")
    s.rect(10, 158, 180, 38, "dg-box", 2)
    s.text(100, 182, "Goes ahead, logged", 13, "dg-label", "middle")
    s.rect(250, 158, 180, 38, "dg-box", 2)
    s.text(340, 182, "A person reviews", 13, "dg-label", "middle")
    arrow(s, 340, 198, 340, 226)
    s.rect(230, 228, 200, 40, "dg-box dg-acc", 2)
    s.text(330, 253, "Unsure or high stakes?", 13, "dg-label dg-strong", "middle")
    arrow(s, 330, 270, 330, 298)
    s.rect(230, 300, 200, 38, "dg-box", 2)
    s.text(330, 324, "Escalate to an expert", 13, "dg-label", "middle")
    arrow(s, 100, 198, 100, 358)
    arrow(s, 330, 340, 330, 358)
    s.rect(10, 360, 420, 40, "dg-box dg-bar", 2)
    s.text(220, 385, "Every decision logged", 14, "dg-label dg-strong", "middle")
    items = ["AI output.", "Confident and low stakes? Yes: Goes ahead, logged.", "No: A person reviews.",
             "Then: Unsure or high stakes? Escalate to an expert.", "Under every path: Every decision logged."]
    return fig("g6", [s], items, cls="dg-g-narrow")


# ---------- G7: four ways to deliver it ----------

G7_STEPS = ["AI in tools you already use", "Automation with an AI step",
            "Assistant that answers from your documents", "Agent with approval steps"]
G7_ARROW = "More integration, cost, and risk"


def g7() -> str:
    desc = ("Four ways to deliver it, rising from left to right: " + ", ".join(G7_STEPS)
            + f". An arrow under them: {G7_ARROW}.")
    wide = Svg("g7w", 880, 280, "Four ways to deliver it", desc, "dg-wide")
    for i, label in enumerate(G7_STEPS):
        x, h = 10 + i * 216, 90 + i * 40
        y = 220 - h
        wide.rect(x, y, 204, h, "dg-box dg-acc" if i == 3 else "dg-box", 2)
        wide.text(x + 16, y + 26, str(i + 1), 13, "dg-num dg-acc-t" if i == 3 else "dg-num")
        lines(wide, x + 16, y + 50, wrap(label, 14, 176), 14, 19, "dg-label dg-strong")
    arrow(wide, 10, 244, 870, 244)
    wide.text(440, 272, G7_ARROW, 14, "dg-label", "middle")
    narrow = Svg("g7n", 360, 370, "Four ways to deliver it", desc, "dg-narrow")
    for i, label in enumerate(G7_STEPS):
        x, y = 40 + i * 20, 10 + i * 82
        narrow.rect(x, y, 310 - i * 20, 72, "dg-box dg-acc" if i == 3 else "dg-box", 2)
        narrow.text(x + 12, y + 20, str(i + 1), 12, "dg-num dg-acc-t" if i == 3 else "dg-num")
        lines(narrow, x + 12, y + 40, wrap(label, 13, 280 - i * 20), 13, 16, "dg-label dg-strong")
    arrow(narrow, 18, 10, 18, 336)
    narrow.text(10, 360, G7_ARROW, 13, "dg-label")
    items = [f"{i + 1}. {label}" for i, label in enumerate(G7_STEPS)] + [f"Arrow: {G7_ARROW}."]
    return fig("g7", [wide, narrow], items, cls="dg-flow", fid="four-ways")  # the Build page links here


# ---------- G8: fix it cheapest first ----------

G8_STEPS = [("1", "Better instructions"), ("2", "Better source material"), ("3", "A different model (rarely needed)")]
G8_CAPTION = "Most fixes happen on step 1 or 2."


def g8() -> str:
    desc = "Three rising steps: " + ", ".join(f"{n} {s}" for n, s in G8_STEPS) + "."
    s = Svg("g8", 480, 250, "Fix it cheapest first", desc, "dg-square")
    for i, (n, label) in enumerate(G8_STEPS):
        x, h = 10 + i * 156, 70 + i * 50
        y = 180 - h
        s.rect(x, y, 144, h, "dg-box dg-acc" if i == 0 else "dg-box", 2)
        s.text(x + 14, y + 28, n, 18, "dg-num dg-acc-t" if i == 0 else "dg-num")
        lines(s, x + 72, 202, wrap(label, 13, 140), 13, 17, "dg-label dg-strong", "middle")
    items = [f"{n} {label}" for n, label in G8_STEPS]
    return fig("g8", [s], items, G8_CAPTION, "dg-g-narrow")


# ---------- G9: the Day 90 decision ----------

G9 = [("Scale", "it met its targets. Fund the rollout and the running cost."),
      ("Pause", "there's a fixable gap. Name the fix and a date."),
      ("Stop", "it won't pay off. Record why and free the budget.")]


def g9() -> str:
    desc = "The Day 90 decision has three branches: " + " ".join(f"{k}: {v}" for k, v in G9)
    wide = Svg("g9w", 760, 310, "The Day 90 decision", desc, "dg-wide")
    wide.rect(10, 125, 150, 60, "dg-box dg-acc", 2)
    wide.text(85, 151, "Day 90", 15, "dg-label dg-strong dg-acc-t", "middle")
    wide.text(85, 171, "decision", 14, "dg-label", "middle")
    for i, (k, v) in enumerate(G9):
        y = 10 + i * 100
        arrow(wide, 162, 155, 236, y + 44)
        wide.rect(240, y, 510, 88, "dg-box", 2)
        wide.text(258, y + 28, k + ":", 15, "dg-label dg-strong")
        lines(wide, 258, y + 52, wrap(v, 14, 480), 14, 18)
    narrow = Svg("g9n", 360, 400, "The Day 90 decision", desc, "dg-narrow")
    narrow.rect(110, 6, 140, 50, "dg-box dg-acc", 2)
    narrow.text(180, 36, "Day 90 decision", 13, "dg-label dg-strong dg-acc-t", "middle")
    for i, (k, v) in enumerate(G9):
        y = 90 + i * 104
        narrow.path(f"M 30 58 V {_n(y + 40)}" if i == 0 else f"M 30 {_n(y - 64)} V {_n(y + 40)}")
        narrow.path(f"M 30 {_n(y + 40)} H 46")
        narrow.head(48, y + 40, 0)
        narrow.rect(50, y, 300, 86, "dg-box", 2)
        narrow.text(64, y + 24, k + ":", 14, "dg-label dg-strong")
        lines(narrow, 64, y + 46, wrap(v, 13, 276), 13, 17)
    narrow.path("M 110 31 H 30 V 58")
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
    wide = Svg("g10w", 980, 300, G10_TITLE, G10_DESC, "dg-wide")
    xs = [(10, 130), (170, 150), (350, 130)]
    for i, ((x, w), label) in enumerate(zip(xs, G10_FLOW)):
        wide.rect(x, 55, w, 50, "dg-box", 2)
        wide.text(x + w / 2, 85, label, 14, "dg-label dg-strong", "middle")
        nxt = xs[i + 1][0] if i < 2 else 517
        arrow(wide, x + w + 2, 80, nxt - 2, 80)
    diamond(wide, 575, 80, 56, "dg-box dg-acc")
    wide.text(575, 76, "Person", 13, "dg-label dg-strong", "middle")
    wide.text(575, 94, "approves?", 13, "dg-label dg-strong", "middle")
    arrow(wide, 633, 80, 698, 80)
    wide.text(665, 70, "Yes", 12, "dg-num", "middle")
    wide.rect(700, 55, 120, 50, "dg-box", 2)
    wide.text(760, 85, G10_YES[0], 14, "dg-label dg-strong", "middle")
    arrow(wide, 822, 80, 848, 80)
    wide.rect(850, 55, 120, 50, "dg-box", 2)
    wide.text(910, 85, G10_YES[1], 14, "dg-label dg-strong", "middle")
    arrow(wide, 575, 138, 575, 186)
    wide.text(585, 166, "No", 12, "dg-num")
    wide.rect(465, 188, 220, 42, "dg-box", 2)
    wide.text(575, 214, G10_NO, 14, "dg-label", "middle")
    wide.rect(10, 252, 960, 40, "dg-box dg-bar", 2)
    wide.text(490, 277, G10_BAR, 14, "dg-label dg-strong", "middle")
    narrow = Svg("g10n", 360, 528, G10_TITLE, G10_DESC, "dg-narrow")
    y = 10
    for label in G10_FLOW:
        narrow.rect(20, y, 180, 40, "dg-box", 2)
        narrow.text(110, y + 25, label, 13, "dg-label dg-strong", "middle")
        arrow(narrow, 110, y + 42, 110, y + 64)
        y += 66
    cy = y + 48
    diamond(narrow, 110, cy, 46, "dg-box dg-acc")
    narrow.text(110, cy - 4, "Person", 12, "dg-label dg-strong", "middle")
    narrow.text(110, cy + 12, "approves?", 12, "dg-label dg-strong", "middle")
    arrow(narrow, 158, cy, 198, cy)
    narrow.text(178, cy - 8, "No", 11, "dg-num", "middle")
    narrow.rect(200, cy - 24, 150, 48, "dg-box", 2)
    narrow.text(275, cy - 4, "Edit or handle", 12, "dg-label", "middle")
    narrow.text(275, cy + 12, "by hand", 12, "dg-label", "middle")
    arrow(narrow, 110, cy + 48, 110, cy + 72)
    narrow.text(120, cy + 64, "Yes", 11, "dg-num")
    y = cy + 74
    for i, label in enumerate(G10_YES):
        narrow.rect(20, y, 180, 40, "dg-box", 2)
        narrow.text(110, y + 25, label, 13, "dg-label dg-strong", "middle")
        if i == 0:
            arrow(narrow, 110, y + 42, 110, y + 64)
        y += 66
    y -= 8
    narrow.rect(10, y, 340, 56, "dg-box dg-bar", 2)
    narrow.text(180, y + 23, "Spending cap and error alert", 13, "dg-label dg-strong", "middle")
    narrow.text(180, y + 42, "on every account", 13, "dg-label dg-strong", "middle")
    narrow.h = int(y + 64)
    items = [f"{i + 1}. {s}." for i, s in enumerate(G10_FLOW)] + [
        f"4. {G10_ASK} Yes: {G10_YES[0]}, then {G10_YES[1]}. No: {G10_NO}.",
        f"Under every path: {G10_BAR}."]
    return fig("g10", [wide, narrow], items, cls="dg-flow")


MAKERS = {"G2": g2, "G3": g3, "G4": g4, "G5": g5, "G6": g6, "G7": g7, "G8": g8, "G9": g9, "G10": g10}


NARROW = {"G3", "G4", "G5", "G6", "G8"}  # the drawings with one shape for every screen: half the page wide in the PDF


def get(key: str) -> str:
    if key not in MAKERS:
        raise SystemExit(f"unknown playbook diagram {key!r}")
    return MAKERS[key]()
