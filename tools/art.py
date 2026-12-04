"""Abstract tile artwork for the homepage and the About page, drawn as SVG files.

Each picture is decoration: it carries no words and no meaning a reader needs, so every <img> that
shows one has alt="". The pictures are drawn from fixed rules and a seed taken from the name, so the
build writes the same bytes every time and --check can compare them. Standard library only.

The colors are the stylesheet's own (--ink, --teal, --amber), written as hex because an SVG loaded
through <img> cannot read the page's CSS variables.
"""
from __future__ import annotations

import hashlib
import math

INK, DEEP, TEAL, AMBER, PALE = "#0a111e", "#101a2b", "#34d1bd", "#f2a31b", "#e9eef6"
W, H = 640, 400


class Rand:
    """A small deterministic generator (xorshift), seeded from a name."""

    def __init__(self, name: str) -> None:
        self.s = int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big") or 1

    def next(self) -> float:
        s = self.s
        s ^= (s << 13) & 0xFFFFFFFFFFFFFFFF
        s ^= s >> 7
        s ^= (s << 17) & 0xFFFFFFFFFFFFFFFF
        self.s = s
        return (s % 1_000_000) / 1_000_000

    def between(self, lo: float, hi: float) -> float:
        return lo + (hi - lo) * self.next()


def n(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def svg(body: str, w: int = W, h: int = H, flip: bool = False) -> str:
    stops = (AMBER, TEAL) if flip else (TEAL, AMBER)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true">\n'
        "<defs>\n"
        f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="{h}"><stop offset="0" stop-color="{stops[0]}"/>'
        f'<stop offset="1" stop-color="{stops[1]}"/></linearGradient>\n'
        f'<radialGradient id="glow" cx="0.7" cy="0.3" r="0.8"><stop offset="0" stop-color="{DEEP}"/>'
        f'<stop offset="1" stop-color="{INK}"/></radialGradient>\n'
        "</defs>\n"
        f'<rect width="{w}" height="{h}" fill="url(#glow)"/>\n'
        f"{body}\n</svg>\n"
    )


# One treatment for every picture: the motif stays inside a 40px inset, strokes are 1.6 wide, and the
# accents stay between 0.25 and 0.7 opacity, so no tile shouts louder than its neighbours.
INSET, STROKE, LO, HI = 40, 1.6, 0.25, 0.7


def op(t: float) -> str:
    """An opacity in the shared range, for t from 0 to 1 (two decimals, so the floor stays 0.25)."""
    return f"{LO + (HI - LO) * max(0.0, min(1.0, t)):.2f}".rstrip("0").rstrip(".")


def rays(name: str) -> str:
    """Thin lines radiating from a centered point."""
    r = Rand(name)
    cx, cy, count = W / 2 + r.between(-30, 30), H / 2 + r.between(-20, 20), 48
    out = []
    for i in range(count):
        a = 2 * math.pi * i / count
        c, s_ = math.cos(a), math.sin(a)
        # the longest ray along this angle that stays inside the inset, so every ray keeps its angle
        room = min((W - INSET - cx) / c if c > 1e-9 else (INSET - cx) / c if c < -1e-9 else math.inf,
                   (H - INSET - cy) / s_ if s_ > 1e-9 else (INSET - cy) / s_ if s_ < -1e-9 else math.inf)
        inner, outer = 34, min(r.between(110, 220), room)
        x1, y1 = cx + inner * c, cy + inner * s_
        x2, y2 = cx + outer * c, cy + outer * s_
        out.append(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(0.5 + 0.5 * math.sin(i * 0.7))}"/>')
    out.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="10" fill="{AMBER}" opacity="{n(HI)}"/>')
    return svg("\n".join(out))


def waves(name: str, w: int = W, h: int = H, lines: int = 26, bleed: bool = False) -> str:
    """Many thin sine lines drifting across the frame. A tile keeps them inside the inset; the hero
    backgrounds (bleed=True) run them edge to edge, since they sit behind the text as a backdrop."""
    r = Rand(name)
    out = []
    amp, freq = r.between(28, 60), r.between(1.2, 2.4)
    pad = 0 if bleed else INSET
    for i in range(lines):
        y0 = h * (0.15 + 0.7 * i / lines) if bleed else pad + amp + (h - 2 * pad - 2 * amp) * i / lines
        phase = i * 0.22 + r.between(0, 0.4)
        pts = []
        for k in range(0, 41):
            x = pad + (w - 2 * pad) * k / 40
            y = y0 + amp * math.sin(freq * 2 * math.pi * k / 40 + phase) * (0.4 + 0.6 * i / lines)
            pts.append(f"{n(x)},{n(y)}")
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(i / lines)}"/>')
    return svg("\n".join(out), w, h)


def arcs(name: str) -> str:
    """Concentric half rings rising from the bottom edge, like a gate seen from above."""
    r = Rand(name)
    cx, cy = W / 2 + r.between(-20, 20), H - INSET
    room = min(cx - INSET, W - INSET - cx, cy - INSET)
    out = []
    for i in range(1, 12):
        rad = 26 * i
        if rad > room:
            break
        out.append(f'<path d="M {n(cx - rad)} {n(cy)} A {rad} {rad} 0 0 1 {n(cx + rad)} {n(cy)}" fill="none" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(1 - i / 12)}"/>')
    return svg("\n".join(out), flip=True)


def dots(name: str) -> str:
    """A halftone field that grows toward one point."""
    r = Rand(name)
    fx, fy = W / 2 + r.between(-60, 60), H / 2 + r.between(-30, 30)
    out = []
    step = 22
    edge = INSET + 8  # the largest dot's radius stays inside the inset
    for gy in range(edge, H - edge + 1, step):
        for gx in range(edge, W - edge + 1, step):
            d = math.hypot(gx - fx, gy - fy)
            rad = max(0.0, 7.0 - d / 34)
            if rad > 0.6:
                fill = TEAL if (gx + gy) % 3 else AMBER
                out.append(f'<circle cx="{gx}" cy="{gy}" r="{n(rad)}" fill="{fill}" opacity="{op(rad / 7)}"/>')
    return svg("\n".join(out))


def bars(name: str) -> str:
    """Horizontal bars of different lengths, like a schedule."""
    r = Rand(name)
    out = []
    count = 12
    span = H - 2 * INSET
    for i in range(count):
        length = r.between(0.25, 0.95)
        bh = span / count * 0.45
        y = INSET + span / count * i + (span / count - bh) / 2
        out.append(f'<rect x="{INSET}" y="{n(y)}" width="{n((W - 2 * INSET) * length)}" height="{n(bh)}" fill="url(#g)" opacity="{op(length)}"/>')
    return svg("\n".join(out))


def ledger(name: str) -> str:
    """Ruled lines and columns of even length, like a ledger page."""
    r = Rand(name)
    out = []
    rows, cols = 12, 5
    for i in range(rows + 1):
        y = INSET + (H - 2 * INSET) * i / rows
        out.append(f'<line x1="{INSET}" y1="{n(y)}" x2="{W - INSET}" y2="{n(y)}" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(0.3 + 0.4 * (i % 3 == 0))}"/>')
    for j in range(cols + 1):
        x = INSET + (W - 2 * INSET) * j / cols
        out.append(f'<line x1="{n(x)}" y1="{INSET}" x2="{n(x)}" y2="{H - INSET}" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(0.2)}"/>')
    for _ in range(9):
        i, j = int(r.between(0, rows)), int(r.between(0, cols))
        x = INSET + (W - 2 * INSET) * j / cols + 10
        y = INSET + (H - 2 * INSET) * i / rows + 6
        out.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n((W - 2 * INSET) / cols - 20)}" height="{n((H - 2 * INSET) / rows - 12)}" fill="{AMBER}" opacity="{op(0.6)}"/>')
    return svg("\n".join(out))


def _nodes(r: Rand, count: int, x0: float, x1: float) -> list[tuple[float, float]]:
    return [(r.between(x0, x1), r.between(INSET + 10, H - INSET - 10)) for _ in range(count)]


def _links(pts: list[tuple[float, float]], k: int = 2) -> list[str]:
    out = []
    for i, (x, y) in enumerate(pts):
        near = sorted(range(len(pts)), key=lambda j: math.hypot(pts[j][0] - x, pts[j][1] - y))[1:k + 1]
        for j in near:
            if j > i:
                out.append(f'<line x1="{n(x)}" y1="{n(y)}" x2="{n(pts[j][0])}" y2="{n(pts[j][1])}" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(0.6)}"/>')
    return out


def network(name: str) -> str:
    """Nodes joined to their nearest neighbours: work handed from step to step."""
    r = Rand(name)
    pts = _nodes(r, 24, INSET + 10, W - INSET - 10)
    out = _links(pts)
    for i, (x, y) in enumerate(pts):
        big = i % 7 == 0
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{7 if big else 4}" fill="{AMBER if big else TEAL}" opacity="{op(1)}"/>')
    return svg("\n".join(out))


def clusters(name: str) -> str:
    """Two groups of nodes joined by a few long links: a partner and its clients."""
    r = Rand(name)
    left, right = _nodes(r, 9, INSET + 10, W * 0.4), _nodes(r, 9, W * 0.6, W - INSET - 10)
    out = _links(left) + _links(right)
    for a, b in ((0, 0), (3, 4), (6, 8)):
        (x1, y1), (x2, y2) = left[a], right[b]
        out.append(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{AMBER}" stroke-width="{STROKE}" stroke-dasharray="4 6" opacity="{op(0.5)}"/>')
    for x, y in left:
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="4" fill="{TEAL}" opacity="{op(1)}"/>')
    for x, y in right:
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="4" fill="{AMBER}" opacity="{op(1)}"/>')
    return svg("\n".join(out))


def merge(name: str) -> str:
    """Two sets of rings that overlap: two companies becoming one."""
    r = Rand(name)
    out = []
    for cx, col in ((W * 0.4 + r.between(-15, 15), TEAL), (W * 0.6 + r.between(-15, 15), AMBER)):
        for i in range(1, 12):
            out.append(f'<circle cx="{n(cx)}" cy="{H / 2}" r="{12 * i}" fill="none" stroke="{col}" stroke-width="{STROKE}" opacity="{op(i / 12)}"/>')
    return svg("\n".join(out))


def lattice(name: str) -> str:
    """Two sets of parallel diagonals, one from each side, that interlock across the middle third:
    two sets of systems brought together."""
    r = Rand(name)
    step, rise = 26, H - 2 * INSET
    tilt = r.between(70, 110)
    out = [f'<clipPath id="l"><rect x="{INSET}" y="{INSET}" width="{n(W * 0.65 - INSET)}" height="{rise}"/></clipPath>',
           f'<clipPath id="r"><rect x="{n(W * 0.35)}" y="{INSET}" width="{n(W * 0.65 - INSET)}" height="{rise}"/></clipPath>',
           '<g clip-path="url(#l)">']
    for k in range(-6, 30):
        x = INSET + k * step
        out.append(f'<line x1="{n(x)}" y1="{H - INSET}" x2="{n(x + tilt)}" y2="{INSET}" stroke="{TEAL}" stroke-width="{STROKE}" opacity="{op(0.5)}"/>')
    out.append('</g>\n<g clip-path="url(#r)">')
    for k in range(-6, 30):
        x = W - INSET - k * step
        out.append(f'<line x1="{n(x)}" y1="{H - INSET}" x2="{n(x - tilt)}" y2="{INSET}" stroke="{AMBER}" stroke-width="{STROKE}" opacity="{op(0.5)}"/>')
    out.append("</g>")
    return svg("\n".join(out))


def gates(name: str) -> str:
    """Level gate lines of equal length, each with an opening: one check after another."""
    r = Rand(name)
    out = []
    count = 5
    for i in range(count):
        y = INSET + 20 + (H - 2 * INSET - 40) * i / (count - 1)
        gap = r.between(W * 0.3, W * 0.62)
        out.append(f'<line x1="{INSET}" y1="{n(y)}" x2="{n(gap)}" y2="{n(y)}" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(0.4 + 0.15 * i)}"/>')
        out.append(f'<line x1="{n(gap + 44)}" y1="{n(y)}" x2="{W - INSET}" y2="{n(y)}" stroke="url(#g)" stroke-width="{STROKE}" opacity="{op(0.4 + 0.15 * i)}"/>')
        out.append(f'<rect x="{n(gap + 16)}" y="{n(y - 6)}" width="12" height="12" fill="{PALE}" opacity="{op(0.8)}"/>')
    return svg("\n".join(out))


# Which picture each tile shows. The keys are the files' names under img/art/. Each tile has its own motif.
ART = {
    "problem-automation": lambda: network("problem-automation"),
    "problem-ai-readiness": lambda: rays("problem-ai-readiness"),
    "problem-ai-governance": lambda: arcs("problem-ai-governance"),
    "problem-operating-cadence": lambda: bars("problem-operating-cadence"),
    "problem-value-decisions": lambda: dots("problem-value-decisions"),
    "problem-launches": lambda: gates("problem-launches"),
    "problem-ma-integration": lambda: merge("problem-ma-integration"),
    "problem-other": lambda: waves("problem-other"),
    "buyer-accounting-firms": lambda: ledger("buyer-accounting-firms"),
    "buyer-acquirers": lambda: lattice("buyer-acquirers"),
    "buyer-partners": lambda: clusters("buyer-partners"),
    "hero": lambda: waves("hero", 1200, 800, lines=44, bleed=True),
    "about-hero": lambda: waves("about-hero", 1200, 800, lines=44, bleed=True),
}

ART_DIR = "img/art"


def outputs() -> dict[str, str]:
    """Every picture, by the path it is served at."""
    return {f"{ART_DIR}/{name}.svg": make() for name, make in ART.items()}
