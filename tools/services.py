"""The services: one source (src/services.json) and the plan grid rendered from it.

Two modes share one card:
  full     the homepage Services section: four plan cards with seven feature rows, the
           specialized card under them;
  compact  one or two named plans for the playbook's help blocks: the header band, the
           outcome, the button and "See all plans", no feature rows.

Every price on the site comes from here. tools/build_frameworks.py checks the FAQ cost
list, the JSON-LD offers, llms.txt and the buyer pages against it.

Python 3 standard library only.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

from tracking import NEW_TAB, NEW_TAB_NOTE, Taxonomy

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "src" / "services.json"
PLANS_BEGIN = "<!-- generated: plans (tools/services.py) -->"
PLANS_END = "<!-- /generated: plans -->"
ARROW_R = '<span class="arrow" aria-hidden="true">&rarr;</span>'
# The four header bands step from the site's teal to its amber, left to right (dark text on each, AA or better).
BANDS = ("band-1", "band-2", "band-3", "band-4")
CHECK = ('<svg class="mark" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false">'
         '<path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"/></svg>')
CROSS = ('<svg class="mark" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false">'
         '<path d="M4.5 4.5l7 7M11.5 4.5l-7 7" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>')


def t(text: str) -> str:
    return html.escape(text, quote=False)


def a(text: str) -> str:
    return html.escape(text, quote=True)


def load(tax: Taxonomy) -> dict:
    """src/services.json, checked against the taxonomy: every service once, the four plans and the
    specialized one, seven rows a plan, a badge on one plan only."""
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    entries = data["plans"] + [data["specialized"]]
    slugs = [e["slug"] for e in entries]
    if sorted(slugs) != sorted(tax.services) or len(set(slugs)) != len(slugs):
        raise SystemExit(f"src/services.json: services {slugs} must be the taxonomy's, once each")
    if len(data["plans"]) != 4 or len(data["features"]) != 7:
        raise SystemExit("src/services.json: four plans and seven feature rows")
    if sum(1 for p in data["plans"] if p.get("badge")) != 1 or data["badge"] != "Recommended first step":
        raise SystemExit("src/services.json: one plan carries the one allowed badge")
    for e in entries:
        e["name"] = tax.services[e["slug"]]["name"]
        e["problem"] = tax.services[e["slug"]]["problem"]
        if e["start_free"] not in tax.frameworks:
            raise SystemExit(f"src/services.json: {e['slug']} starts free with an unknown framework")
        if not re.fullmatch(r"from \$[\d,]+", e["price"]):
            raise SystemExit(f"src/services.json: {e['slug']} price must read 'from $N'")
        e["pill"] = f"{e['format']} · {e['price']}" + (f" {e['price_suffix']}" if e.get("price_suffix") else "")
        e["unit"] = "fixed fee · " + e["format"][0].lower() + e["format"][1:]
        if e.get("credit_note") and e["credit_note"] not in e["included"]:
            raise SystemExit(f"src/services.json: {e['slug']} credit note is not in its What's included copy")
    for p in data["plans"]:
        if len(p["features"]) != 7 or not all(isinstance(x, bool) for x in p["features"]):
            raise SystemExit(f"src/services.json: {p['slug']} needs seven yes/no rows")
    data["by_slug"] = {e["slug"]: e for e in entries}
    return data


def formats(data: dict) -> dict[str, str]:
    """Each service's format and price as one line ("2 to 3 weeks · from $2,500"), by slug."""
    return {slug: e["pill"] for slug, e in data["by_slug"].items()}


def _price(e: dict) -> str:
    suffix = f' <span class="plan-per">{t(e["price_suffix"])}</span>' if e.get("price_suffix") else ""
    return f'<p class="plan-price">{t(e["price"])}{suffix}</p>'


def _band(e: dict, band: str, heading: str) -> str:
    return (
        f'<div class="plan-band {band}">\n'
        f'<{heading} class="plan-name">{t(e["name"])}</{heading}>\n'
        f'{_price(e)}\n'
        f'<p class="plan-unit">{t(e["unit"])}</p>\n'
        "</div>"
    )


def _talk(e: dict, tax: Taxonomy, cls: str = "btn btn-primary") -> str:
    attrs = tax.attrs("service_interest", service=e["slug"], problem=e["problem"], action="book")
    return (f'<a class="{cls}" href="{a(tax.calcom)}"{NEW_TAB}{attrs}>Talk about this{NEW_TAB_NOTE}'
            f"&nbsp;{ARROW_R}</a>")


def _free(e: dict, tax: Taxonomy, paths: dict[str, str]) -> str:
    attrs = tax.attrs("service_interest", service=e["slug"], problem=e["problem"], action="framework")
    return (f'<p class="plan-free">Start free: <a href="{a(paths[e["start_free"]])}"{attrs}>'
            f'{t(e["start_free_label"])}</a></p>')


def _features(data: dict, p: dict) -> str:
    rows = []
    for label, yes in zip(data["features"], p["features"]):
        state, mark, note = ("yes", CHECK, "Included: ") if yes else ("no", CROSS, "Not included: ")
        rows.append(f'<li class="{state}">{mark}<span class="sr-only">{note}</span>{t(label)}</li>')
    return '<ul class="plan-features">\n' + "\n".join(rows) + "\n</ul>"


def plan_card(data: dict, p: dict, i: int, tax: Taxonomy, paths: dict[str, str]) -> str:
    badge = p.get("badge")
    cls = "card plan" + (" plan-recommended" if badge else "")
    flag = f'<p class="plan-badge"><span class="badge">{t(data["badge"])}</span></p>\n' if badge else ""
    note = f'<p class="plan-note">{t(p["credit_note"])}</p>\n' if p.get("credit_note") else ""
    return (
        f'<article class="{cls}" id="svc-{p["slug"]}">\n'
        f"{flag}{_band(p, BANDS[i], 'h3')}\n"
        f'<p class="plan-outcome">{t(p["outcome"])}</p>\n'
        f"{_features(data, p)}\n"
        f'<p class="plan-cta">{_talk(p, tax)}</p>\n'
        f'<div class="plan-foot">\n{note}'
        f"{_free(p, tax, paths)}\n"
        '<details class="plan-scope">\n<summary>Full scope</summary>\n'
        f'<p>{t(p["included"])}</p>\n</details>\n'
        "</div>\n</article>"
    )


def special_card(data: dict, tax: Taxonomy, paths: dict[str, str]) -> str:
    s = data["specialized"]
    scope = "\n".join(f"<li>{t(x)}</li>" for x in s["scope"])
    return (
        f'<article class="card plan plan-special" id="svc-{s["slug"]}">\n'
        f'<div class="plan-band band-special">\n'
        f'<p class="plan-kind">{t(s["label"])}</p>\n'
        f'<h3 class="plan-name">{t(s["name"])}</h3>\n'
        f"{_price(s)}\n"
        f'<p class="plan-unit">{t(s["unit"])}</p>\n'
        "</div>\n"
        '<div class="plan-special-body">\n'
        f'<p class="plan-who">{t(s["who"])}</p>\n'
        f'<p class="plan-outcome">{t(s["outcome"])}</p>\n'
        f'<ul class="plan-scope-list">\n{scope}\n</ul>\n'
        f'<p class="plan-scope-note">{t(s["scope_note"])}</p>\n'
        f'<div class="plan-special-links">\n<p class="plan-cta">{_talk(s, tax)}</p>\n{_free(s, tax, paths)}\n</div>\n'
        "</div>\n"
        "</article>"
    )


def full_grid(data: dict, tax: Taxonomy, paths: dict[str, str], special: bool = True) -> str:
    """The four plans side by side, and the specialized card under them (the homepage)."""
    cards = "\n".join(plan_card(data, p, i, tax, paths) for i, p in enumerate(data["plans"]))
    out = f'<div class="plan-grid">\n{cards}\n</div>'
    if special:
        out += "\n" + special_card(data, tax, paths)
    return out


def compact(data: dict, slugs: list[str], tax: Taxonomy, location: str) -> str:
    """One or two named plans for a help block: band, outcome, button, and See all plans."""
    order = [p["slug"] for p in data["plans"]]
    cards = []
    for slug in slugs:
        if slug not in order:
            raise SystemExit(f"compact plan card: {slug!r} is not one of the four plans")
        i = order.index(slug)
        p = data["plans"][i]
        cards.append(
            f'<article class="card plan plan-compact">\n'
            f"{_band(p, BANDS[i], 'h3')}\n"
            f'<p class="plan-outcome">{t(p["outcome"])}</p>\n'
            f'<p class="plan-cta">{_talk(p, tax)}</p>\n'
            "</article>"
        )
    see = tax.attrs("cta_click", location=location, target="services")
    return (
        f'<div class="plan-grid plan-grid-compact">\n' + "\n".join(cards) + "\n</div>\n"
        f'<p class="plan-all"><a class="text-link" href="/#services"{see}>See all plans&nbsp;{ARROW_R}</a></p>'
    )


def fill_home(page: str, data: dict, tax: Taxonomy, paths: dict[str, str]) -> str:
    """index.html with the plan grid written between its markers."""
    b, e = page.find(PLANS_BEGIN), page.find(PLANS_END)
    if b < 0 or e < b:
        raise SystemExit("index.html: plans markers missing")
    return page[:b] + PLANS_BEGIN + "\n" + full_grid(data, tax, paths) + "\n" + page[e:]
