"""The services: one source (src/services.json) and the views rendered from it.

Two views:
  pane     the homepage Services section: one service at a time. The recommended first step comes
           first. Each panel shows the fee band (with the buttons), the outcome, what's included as a
           list, and How it works as numbered steps. Without the page script the tabs are a list of links
           and every panel shows, one under another; with it (TABS_JS) one panel shows at a time: a row of
           tabs from BREAK up, and below BREAK a header per service that opens it in place. The playbook
           overview's help block uses the same pane and the same script, without the specialized service.
           A service sold in tiers shows them side by side in its panel. Under the panels:
           the advisory hours line, the line on credits and the handover line;
  compact  one or two named plans for the playbook's help blocks: the header band, the
           outcome, the button and "See all plans".

Each service and tier shows one fee line, set by price_display in src/services.json: its price ("From $7,500
fixed"), or "Scoped on our call" for a service that shows none, or the one fee line "Fixed fee, scoped on our
call" for all. The same source fills the homepage's start line, How I help links and cost answers (fill_home), the About
page's Ways to start line (fill_ways) and llms.txt (fill_llms). tools/build_frameworks.py refuses any other service price anywhere it writes.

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
TABS_BEGIN = "/* generated: tabs (tools/services.py) */"
TABS_END = "/* /generated: tabs */"
ARROW_R = '<span class="arrow" aria-hidden="true">&rarr;</span>'
# The four header bands step from the site's teal to its amber, left to right (dark text on each, AA or better).
BANDS = ("band-1", "band-2", "band-3", "band-4")
# The pane's colors by place in the row: the same four steps, and the full gradient for the specialized service.
PANE_COLORS = ("svc-c1", "svc-c2", "svc-c3", "svc-c4", "svc-c5")
# Where the pane turns from one header a service (narrower) into a row of tabs (wider): the script and
# style.css must agree, and fill_home checks that they do.
BREAK = "56rem"
REPEAT = ('<svg class="svc-rep" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false">'
          '<path d="M13 8a5 5 0 1 1-1.6-3.7M13 2.5v3h-3" fill="none" stroke="currentColor" stroke-width="1.8" '
          'stroke-linecap="round" stroke-linejoin="round"/></svg>')
# Words of 'included' that its list form may leave out (the list replaces them).
LIST_DROPS = {"with", "get", "includes"}
# Short forms a tab may use that its full name spells out.
TAB_SHORT = {"ops"}
# A step's label may name what the copy says as a verb.
STEP_FORMS = {"approvals": "approving"}
CHECK = ('<svg class="mark" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false">'
         '<path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"/></svg>')


def t(text: str) -> str:
    return html.escape(text, quote=False)


def a(text: str) -> str:
    return html.escape(text, quote=True)


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9$]+(?:[-'][a-z0-9]+)*", text.lower()))


DISPLAYS = ("recommended", "all", "none")
PRICE = re.compile(r"^(?:From )?\$\d{1,3}(?:,\d{3})*(?: fixed(?:, quoted by size)?| per half day| a month| for the [a-z ]+)$")
HOURS_PRICE = re.compile(r"^\$\d{1,3} an hour$")
AMOUNT = re.compile(r"\$\d{1,3}(?:,\d{3})*")


def fee_line(data: dict, e: dict) -> str:
    """The one line of what a service or a tier costs, as price_display says."""
    mode = data["price_display"]
    if mode == "none":
        return data["fee"]
    if mode == "all" and not e.get("price"):
        raise SystemExit(f"src/services.json: price_display all, and {e['slug']} has no price")
    return e.get("price") or data["scoped"]


def load(tax: Taxonomy) -> dict:
    """src/services.json, checked against the taxonomy: every service once, the four plans and the
    specialized one, a badge on one plan only, each list the scope's own words and none of them left out,
    each tab a few words of its name, each step label made of the service's own words, each tier with its
    own fee, outcome and credit line."""
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    entries = data["plans"] + [data["specialized"]]
    slugs = [e["slug"] for e in entries]
    if sorted(slugs) != sorted(tax.services) or len(set(slugs)) != len(slugs):
        raise SystemExit(f"src/services.json: services {slugs} must be the taxonomy's, once each")
    if len(data["plans"]) != 4:
        raise SystemExit("src/services.json: four plans")
    if sum(1 for p in data["plans"] if p.get("badge")) != 1 or data["badge"] != "Recommended first step":
        raise SystemExit("src/services.json: one plan carries the one allowed badge")
    if data["price_display"] not in DISPLAYS:
        raise SystemExit(f"src/services.json: price_display must be one of {DISPLAYS}")
    for e in entries:
        if not e.get("name"):
            raise SystemExit(f"src/services.json: {e['slug']} has no name")
        e["problem"] = tax.services[e["slug"]]["problem"]
        if e["start_free"] not in tax.frameworks:
            raise SystemExit(f"src/services.json: {e['slug']} starts free with an unknown framework")
        # A price only in "price", in one of the shapes the site uses; never in the outcome or the format,
        # and never a founding-client price.
        if "price_suffix" in e or re.search(r"\$\s?\d", e["outcome"] + e["format"]):
            raise SystemExit(f"src/services.json: {e['slug']} carries a price outside 'price'")
        if "price" in e and not PRICE.match(e["price"]):
            raise SystemExit(f"src/services.json: {e['slug']} price {e['price']!r} is not 'From $N fixed' or alike")
        if "founding" in json.dumps(e).lower():
            raise SystemExit(f"src/services.json: {e['slug']} mentions a founding-client price; the site shows none")
        e["fee"] = fee_line(data, e)
        load_tiers(data, e)
        e["pill"] = f"{e['format']} · {e['fee']}"
        if e["tiers"]:
            e["pill"] = "; ".join(f"{x['name']}, {x['format']} · {x['fee']}" for x in e["tiers"])
        e["unit"] = e["format"]
        if e.get("credit_note") and e["credit_note"] not in e["included"]:
            raise SystemExit(f"src/services.json: {e['slug']} credit note is not in its What's included copy")
        e["lead"] = e.get("lead", e.get("who", ""))
        e["note"] = e.get("note", e.get("scope_note", ""))
        listed = " ".join([e["lead"], *e["scope"], e["note"], e.get("credit_note", "")])
        extra = words(listed) - words(e["included"])
        missing = words(e["included"]) - words(listed) - LIST_DROPS
        if extra or missing or not e["scope"]:
            raise SystemExit(f"src/services.json: {e['slug']} list differs from its scope: "
                             f"added {sorted(extra)}, left out {sorted(missing)}")
        tab = e.get("tab", "")
        if not tab or len(tab) > 28 or words(tab) - words(e["name"]) - TAB_SHORT:
            raise SystemExit(f"src/services.json: {e['slug']} tab {tab!r} must be a few words of its name "
                             f"{e['name']!r} (28 characters at most)")
        own = words(" ".join([e["name"], e["outcome"], e["format"], e["included"]]))
        how = e["how"]
        if set(how) - {"steps", "accent"} or not 3 <= len(how["steps"]) <= 5:
            raise SystemExit(f"src/services.json: {e['slug']} how is 3 to 5 steps and an accent, nothing else")
        for s in how["steps"]:
            ok = isinstance(s, str) or (isinstance(s, dict) and (set(s) == {"gate"} or set(s) == {"step", "repeat"}))
            label = s if isinstance(s, str) else s.get("gate", s.get("step", "")) if isinstance(s, dict) else ""
            if not ok or not isinstance(label, str) or not label or len(label) > 40:
                raise SystemExit(f"src/services.json: {e['slug']} step {s!r} must be a label of 40 characters "
                                 "at most, {\"gate\": label} or {\"step\": label, \"repeat\": true}")
            strange = {w for w in words(label) if STEP_FORMS.get(w, w) not in own}
            if strange:
                raise SystemExit(f"src/services.json: {e['slug']} step {label!r} uses {sorted(strange)}, not in its copy")
        if not 0 <= how["accent"] < len(how["steps"]):
            raise SystemExit(f"src/services.json: {e['slug']} steps accent out of range")
    if sorted(data["order"]) != sorted(slugs) or data["order"][0] != next(p["slug"] for p in data["plans"] if p.get("badge")):
        raise SystemExit("src/services.json: order lists every service once, the recommended first step first")
    data["by_slug"] = {e["slug"]: e for e in entries}
    load_hours(data, tax)
    return data


def load_tiers(data: dict, e: dict) -> None:
    """The ways to buy one service: two, each with a name, a format, an outcome, a fee and a credit line. The
    full one carries the service's own price, format and outcome, which the compact cards show."""
    e["tiers"] = e.get("tiers", [])
    for x in e["tiers"]:
        if not all(x.get(k) for k in ("id", "name", "format", "outcome", "credit_note")):
            raise SystemExit(f"src/services.json: {e['slug']} tier {x.get('id')!r} needs a name, format, outcome and credit_note")
        if "price" in x and not PRICE.match(x["price"]):
            raise SystemExit(f"src/services.json: {e['slug']} tier price {x['price']!r} is not '$N fixed' or alike")
        if AMOUNT.search(x["outcome"] + x["format"] + x["credit_note"]):
            raise SystemExit(f"src/services.json: {e['slug']} tier {x['id']} carries a price outside 'price'")
        x["fee"] = fee_line(data, {**x, "slug": f"{e['slug']} tier {x['id']}"})
    full = [x for x in e["tiers"] if x.get("full")]
    if e["tiers"] and (len(e["tiers"]) != 2 or len(full) != 1
                       or any(full[0].get(k) != e.get(k) for k in ("price", "format", "outcome"))):
        raise SystemExit(f"src/services.json: {e['slug']} has two tiers, one of them full with the service's own "
                         "price, format and outcome")


def load_hours(data: dict, tax: Taxonomy) -> None:
    """Advisory hours (a line under the panels, not a tab) and the FAQ answers that name a price, filled in."""
    h, none = data["advisory"], data["price_display"] == "none"
    if h["slug"] != tax.hours["slug"] or not HOURS_PRICE.match(h["price"]):
        raise SystemExit("src/services.json: advisory needs the taxonomy's slug and a price like '$N an hour'")
    if any(AMOUNT.search(x) for x in [h["line"], h["line_none"], data["credits_line"], data["handover_line"],
                                      data["start_line"], data["start_line_none"], data["ways_label"],
                                      *(v for f in data["faq"] for v in f.values())]):
        raise SystemExit("src/services.json: an amount written into the advisory line, the credits line, the start "
                         "line or an FAQ answer; use {hours} or {check-up}")
    check_up = next(x for e in data["by_slug"].values() for x in e["tiers"] if x["id"] == "check-up")
    fills = {"{hours}": data["hours_fee"] if none else h["price"],
             "{check-up}": "" if none else AMOUNT.search(check_up["price"]).group(0)}

    def fill(text: str) -> str:
        for k, v in fills.items():
            text = text.replace(k, v)
        return text

    h["fee"] = fills["{hours}"]
    h["text"] = fill(h["line_none"] if none else h["line"])
    if h["name"] not in h["text"]:
        raise SystemExit(f"src/services.json: the advisory line must hold {h['name']!r}, its link's words")
    data["start"] = fill(data["start_line_none"] if none else data["start_line"])
    if check_up["name"] not in data["start"]:
        raise SystemExit(f"src/services.json: the start line must hold {check_up['name']!r}, its link's words")
    data["answers"] = {f["q"]: fill(f["none"] if none else f["a"]) for f in data["faq"]}


def shown_fees(data: dict) -> set[str]:
    """Every fee line the site shows that is a price."""
    fees = {e["fee"] for e in data["by_slug"].values()} | {x["fee"] for e in data["by_slug"].values() for x in e["tiers"]}
    return {x for x in fees | {data["advisory"]["fee"]} if "$" in x}


def formats(data: dict) -> dict[str, str]:
    """Each service's format and fee as one line ("2 to 4 weeks · From $7,500 fixed"), by slug; a service sold
    in tiers names each."""
    return {slug: e["pill"] for slug, e in data["by_slug"].items()}


def _fee(e: dict) -> str:
    return f'<p class="plan-fee">{t(e["fee"])}</p>'


def _band(e: dict, band: str, heading: str) -> str:
    return (
        f'<div class="plan-band {band}">\n'
        f'<{heading} class="plan-name">{t(e["name"])}</{heading}>\n'
        f'{_fee(e)}\n'
        f'<p class="plan-unit">{t(e["unit"])}</p>\n'
        "</div>"
    )


def _talk(e: dict, tax: Taxonomy, cls: str = "btn btn-primary", tier: dict | None = None) -> str:
    # The full tier's button is the service's own: it reports as it did before there were tiers.
    extra = {"tier": tier["id"]} if tier and not tier.get("full") else {}
    what = f'<span class="sr-only">: {t(tier["name"])}</span>' if tier else ""
    attrs = tax.attrs("service_interest", service=e["slug"], problem=e["problem"], action="book", **extra)
    return (f'<a class="{cls}" href="{a(tax.calcom)}"{NEW_TAB}{attrs}>Talk about this{what}{NEW_TAB_NOTE}'
            f"&nbsp;{ARROW_R}</a>")


def _free(e: dict, tax: Taxonomy, paths: dict[str, str]) -> str:
    attrs = tax.attrs("service_interest", service=e["slug"], problem=e["problem"], action="framework")
    return (f'<p class="plan-free">Start free: <a href="{a(paths[e["start_free"]])}"{attrs}>'
            f'{t(e["start_free_label"])}</a></p>')


def steps(e: dict) -> str:
    """How it works: the service's steps as a numbered list. Each step has a mark (its number, or a diamond
    for a checkpoint) and its label; the step the service ends on is filled and bold; a recurring step carries a
    small return arrow. style.css lays the list out in a row when there is room, else in a column."""
    how = e["how"]
    items, n = [], 0
    for i, s in enumerate(how["steps"]):
        cls = ["svc-step"]
        if i == how["accent"]:
            cls.append("svc-key")
        if isinstance(s, dict) and "gate" in s:
            cls.append("svc-gate")
            mark = '<span class="svc-mark" aria-hidden="true"></span>'
            label = f'{t(s["gate"])} checkpoint'
        else:
            n += 1
            mark = f'<span class="svc-mark">{n:02d}</span>'
            label = t(s if isinstance(s, str) else s["step"])
            if isinstance(s, dict) and s.get("repeat"):
                # the arrow stays on the line of the last word: alone on a line it reads as a mark of its own
                first, _, last = label.rpartition(" ")
                label = (first + " " if first else "") + f'<span class="svc-nw">{last} {REPEAT}</span>'
        # the space keeps number and label apart in plain text (a reader view, a text fetcher); the grid
        # does not draw it
        items.append(f'<li class="{" ".join(cls)}">{mark} <span class="svc-step-t">{label}</span></li>')
    return '<ol class="svc-steps" role="list">\n' + "\n".join(items) + "\n</ol>"


def _tiers(e: dict, tax: Taxonomy) -> str:
    """The ways to buy a service, side by side (one under another on a narrow screen): name, fee, format,
    outcome, credit line and button each."""
    out = []
    for x in e["tiers"]:
        out.append(f'<div class="svc-tier" data-tier="{a(x["id"])}">\n'
                   f'<h4 class="svc-tier-name">{t(x["name"])}</h4>\n'
                   f"{_fee(x)}\n"
                   f'<p class="plan-unit">{t(x["format"])}</p>\n'
                   f'<p class="svc-tier-outcome">{t(x["outcome"])}</p>\n'
                   f'<p class="svc-tier-credit">{t(x["credit_note"])}</p>\n'
                   f'<p class="plan-cta">{_talk(e, tax, tier=x)}</p>\n</div>')
    return '<div class="svc-tiers">\n' + "\n".join(out) + "\n</div>"


def _panel(data: dict, e: dict, tax: Taxonomy, paths: dict[str, str]) -> str:
    """One service's panel: the band (badge or kind, name, fee, format, buttons), the outcome, what's
    included, and How it works. A service sold in tiers has them in its band, which then runs the panel's
    full width; its scope and steps are the full tier's, and say so."""
    flag = ""
    if e.get("badge"):
        flag = f'<p class="svc-flag"><span class="badge">{t(data["badge"])}</span></p>\n'
    elif e.get("label"):
        flag = f'<p class="plan-kind">{t(e["label"])}</p>\n'
    lead = f'<p class="svc-lead">{t(e["lead"])}</p>\n' if e["lead"] else ""
    items = "\n".join(f"<li>{CHECK}{t(x)}</li>" for x in e["scope"])
    note = f'<p class="svc-note">{t(e["note"])}</p>\n' if e["note"] else ""
    credit = f'<p class="svc-credit">{t(e["credit_note"])}</p>\n' if e.get("credit_note") else ""
    if e["tiers"]:
        full = next(x for x in e["tiers"] if x.get("full"))
        cls, outcome = " svc-tiered", ""
        fees = f'{_tiers(e, tax)}\n{_free(e, tax, paths)}\n'
        included, how = f"What's included in the {full['name']}", f"How the {full['name']} works"
    else:
        cls, outcome = "", f'<p class="svc-outcome">{t(e["outcome"])}</p>\n'
        fees = (f"{_fee(e)}\n"
                f'<p class="plan-unit">{t(e["unit"])}</p>\n'
                '<div class="svc-actions">\n'
                f'<p class="plan-cta">{_talk(e, tax)}</p>\n'
                f"{_free(e, tax, paths)}\n"
                "</div>\n")
        included, how = "What's included", "How it works"
    return (
        f'<article class="card svc-panel {color(data, e)}{cls}" id="svc-{e["slug"]}">\n'
        '<div class="svc-head">\n'
        f"{flag}"
        f'<h3 class="plan-name">{t(e["name"])}</h3>\n'
        f"{fees}"
        "</div>\n"
        '<div class="svc-body">\n'
        f"{outcome}"
        f'<h4 class="svc-sub">{t(included)}</h4>\n'
        f'{lead}<ul class="svc-list">\n{items}\n</ul>\n'
        f"{note}{credit}"
        "</div>\n"
        '<div class="svc-how">\n'
        f'<h4 class="svc-sub">{t(how)}</h4>\n'
        f"{steps(e)}\n"
        "</div>\n"
        "</article>"
    )


def order(data: dict, special: bool = True) -> list[dict]:
    """The pane's services in the source's order: the recommended first step first (it is also the panel shown
    when the page opens). special=False leaves the specialized service out."""
    return [data["by_slug"][s] for s in data["order"] if special or s != data["specialized"]["slug"]]


def color(data: dict, e: dict) -> str:
    """A plan's pane color by its place among the plans (teal to amber); the specialized one the full gradient."""
    if e is data["specialized"]:
        return PANE_COLORS[4]
    return PANE_COLORS[[s for s in data["order"] if s != data["specialized"]["slug"]].index(e["slug"])]


def pane(data: dict, tax: Taxonomy, paths: dict[str, str], location: str, special: bool = True) -> str:
    """The services as one pane: a list of links to the panels (the page script makes them tabs, or a header
    above each panel on narrow screens), then one panel a service. location is the links' analytics location
    (services on the homepage, start on the playbook overview). Each link holds the short name, the format and, for the recommended first
    step, the badge's words; the tabs show the name only."""
    tabs, panels = [], []
    for e in order(data, special):
        flag = f'<span class="svc-tab-flag">{t(data["badge"])}</span> ' if e.get("badge") else ""
        attrs = tax.attrs("service_tab", service=e["slug"], location=location)
        size = ", or ".join(x["format"] for x in e["tiers"]) or e["format"]
        # spaces between the parts, so the link reads "Readiness Assessment 2 to 3 weeks", not "Assessment2"
        tabs.append(f'<a class="svc-tab {color(data, e)}" href="#svc-{e["slug"]}"{attrs}>{flag}'
                    f'<span class="svc-tab-name">{t(e["tab"])}</span> '
                    f'<span class="svc-tab-format">{t(size)}</span></a>')
        panels.append(_panel(data, e, tax, paths))
    return (
        '<div class="svc-pane">\n'
        '<div class="svc-tabs" data-label="Services">\n' + "\n".join(tabs) + "\n</div>\n"
        + "\n".join(panels) + "\n</div>\n" + under(data, tax)
    )


def under(data: dict, tax: Taxonomy) -> str:
    """Under the panels, wherever they render: advisory hours (its name is a booking link), the credits line
    and the handover line."""
    h = data["advisory"]
    attrs = tax.attrs("service_interest", service=tax.hours["slug"], problem=tax.hours["problem"], action="book")
    link = f'<a class="text-link svc-hours-link" href="{a(tax.calcom)}"{NEW_TAB}{attrs}>{t(h["name"])}{NEW_TAB_NOTE}</a>'
    return (f'<p class="svc-hours">{t(h["text"]).replace(t(h["name"]), link, 1)}</p>\n'
            f'<p class="svc-credits">{t(data["credits_line"])}</p>\n'
            f'<p class="svc-handover">{t(data["handover_line"])}</p>')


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


def fill_faq(page: str, data: dict) -> str:
    """The FAQ answers that name a price, written from the source under their questions."""
    for q, answer in data["answers"].items():
        page, n = re.subn(rf"(<summary>{re.escape(t(q))}</summary>\n<p>).*?(</p>\n</details>)",
                          lambda m: m.group(1) + t(answer) + m.group(2), page, flags=re.S)
        if n != 1:
            raise SystemExit(f"index.html FAQ: one {q!r} expected, found {n}")
    return page


def fill_names(page: str, data: dict) -> str:
    """The problem cards' How I help links, each with its service's name from the source."""
    def name(m: re.Match) -> str:
        if m.group(2) not in data["by_slug"]:
            raise SystemExit(f"index.html: How I help names {m.group(2)!r}, not a service")
        return m.group(1) + t(data["by_slug"][m.group(2)]["name"]) + "</a>"
    return re.sub(r'(<p class="how">How I help: <a href="#svc-([a-z0-9-]+)"[^>]*>)[^<]*</a>', name, page)


def _tiered(data: dict) -> dict:
    """The service sold in tiers (the Check-up and the Full Assessment)."""
    return next(e for e in data["by_slug"].values() if e["tiers"])


def fill_start(page: str, data: dict) -> str:
    """The homepage's start line, under the hero buttons: the smallest way to begin and what it costs. The
    Check-up's name links to its panel in the services section."""
    e = _tiered(data)
    name = t(next(x["name"] for x in e["tiers"] if not x.get("full")))
    link = f'<a href="#svc-{e["slug"]}">{name}</a>'
    page, n = re.subn(r'(<p class="hero-start">).*?(</p>)',
                      lambda m: m.group(1) + t(data["start"]).replace(name, link, 1) + m.group(2), page, flags=re.S)
    if n != 1:
        raise SystemExit(f"index.html: one hero-start line expected, found {n}")
    return page


def fill_ways(page: str, data: dict) -> str:
    """The About page's Ways to start line: each tier with its fee line, its name a link to the homepage panel."""
    e, marker = _tiered(data), "<!-- ways to start -->"
    if page.count(marker) != 1:
        raise SystemExit("src/about.html.in: one ways to start marker expected")
    ways = " ".join(f'<span><a class="text-link" href="/#svc-{e["slug"]}">{t(x["name"])}</a>: {t(x["fee"])}.</span>'
                    for x in e["tiers"])
    return page.replace(marker, f'<p class="ways"><strong>{t(data["ways_label"])}</strong> {ways}</p>')


def fill_llms(text: str, data: dict) -> str:
    """llms.txt from src/llms.txt.in: {{name:<slug>}} is a service's name, {{services}} the list of services
    with their outcomes, formats, fees and credit lines, then advisory hours and the credits line."""
    rows = []
    for e in order(data):
        if e["tiers"]:
            rows.append(f"- {e['name']}, in two sizes:")
            rows += [f"  - {x['name']}: {x['outcome']} {x['format']}. {x['fee']}. {x['credit_note']}" for x in e["tiers"]]
        else:
            credit = f" {e['credit_note']}" if e.get("credit_note") else ""
            rows.append(f"- {e['name']}: {e['outcome']} {e['format']}. {e['fee']}.{credit}")
    rows.append(f"- {data['advisory']['text']}")
    text = text.replace("{{services}}", "\n".join(rows) + f"\n\n{data['credits_line']}")
    text = re.sub(r"\{\{name:([a-z0-9-]+)\}\}", lambda m: data["by_slug"][m.group(1)]["name"], text)
    if "{{" in text:
        raise SystemExit("src/llms.txt.in: a placeholder nothing fills")
    return text


def fill_home(page: str, data: dict, tax: Taxonomy, paths: dict[str, str]) -> str:
    """index.html with the services pane written between its markers, the tabs script in the page script, the
    start line, the How I help links' names and the FAQ's cost answers. style.css must switch the pane at the
    script's breakpoint."""
    page = fill_start(fill_faq(fill_names(page, data), data), data)
    css = (ROOT / "style.css").read_text(encoding="utf-8")
    block = css[css.find("/* ---------- Services: one pane"):css.find("/* ---------- Compact plans")]
    if f"@media (min-width: {BREAK})" not in block or f"(min-width: {BREAK})" not in TABS_JS:
        raise SystemExit(f"style.css and the tabs script must both switch the services pane at {BREAK}")
    b, e = page.find(PLANS_BEGIN), page.find(PLANS_END)
    if b < 0 or e < b:
        raise SystemExit("index.html: plans markers missing")
    page = page[:b] + PLANS_BEGIN + "\n" + pane(data, tax, paths, "services") + "\n" + page[e:]
    b, e = page.find(TABS_BEGIN), page.find(TABS_END)
    if b < 0 or e < b:
        raise SystemExit("index.html: tabs script markers missing from the page script")
    return page[:b] + TABS_BEGIN + "\n" + TABS_JS + TABS_END + page[e + len(TABS_END):]


# ---------- The tabs script: the homepage's existing page script carries it (no other script) ----------

TABS_JS = """/* The services pane: one service at a time. From 56rem up each link above the panels becomes a tab (a
   button with the same analytics attributes); below it each panel gets a header (the same, inside a
   heading) that opens it in place, one at a time. A link to #svc-<slug> opens that service. The analytics
   event stays only on a control that would open another service, so a click on the open one counts
   nothing. Without this script the links are a list and every panel shows, one under another. Nothing is
   stored. */
(function () {
  function init() {
    var list = document.querySelector(".svc-tabs");
    if (!list || !list.querySelectorAll || !window.addEventListener) { return; }
    var tabs = [], heads = [], panels = [], events = [];
    function button(a, cls) {
      var b = document.createElement("button");
      b.type = "button";
      for (var i = 0; i < a.attributes.length; i++) {
        var at = a.attributes[i];
        if (at.name !== "href" && at.name !== "class") { b.setAttribute(at.name, at.value); }
      }
      b.className = a.className.replace("svc-tab", cls);
      b.innerHTML = a.innerHTML;
      return b;
    }
    Array.prototype.forEach.call(list.querySelectorAll("a.svc-tab"), function (a) {
      var panel = document.getElementById((a.getAttribute("href") || "").slice(1));
      if (!panel) { return; }
      var head = button(a, "svc-acc"), h = document.createElement("div");
      head.id = "acc-" + panel.id;
      head.setAttribute("aria-controls", panel.id);
      head.insertAdjacentHTML("beforeend", '<span class="svc-acc-icon" aria-hidden="true"></span>');
      h.className = "svc-acc-h";
      h.setAttribute("role", "heading");
      h.setAttribute("aria-level", "3");
      h.appendChild(head);
      panel.parentNode.insertBefore(h, panel);
      var tab = button(a, "svc-tab");
      tab.id = "tab-" + panel.id;
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", panel.id);
      events.push(a.getAttribute("data-umami-event"));
      a.parentNode.replaceChild(tab, a);
      tabs.push(tab);
      heads.push(head);
      panels.push(panel);
    });
    if (!tabs.length) { return; }
    list.setAttribute("role", "tablist");
    list.setAttribute("aria-label", list.getAttribute("data-label") || "Services");
    list.parentNode.className += " svc-on";
    var mq = window.matchMedia ? window.matchMedia("(min-width: 56rem)") : null;
    var wide = !mq || mq.matches, cur = -1, moved = false;
    function render() {
      for (var j = 0; j < panels.length; j++) {
        var on = j === cur, p = panels[j];
        tabs[j].setAttribute("aria-selected", on ? "true" : "false");
        tabs[j].tabIndex = on || (cur < 0 && j === 0) ? 0 : -1;
        heads[j].setAttribute("aria-expanded", on ? "true" : "false");
        p.hidden = !on;
        if (wide) {
          p.setAttribute("role", "tabpanel");
          p.setAttribute("aria-labelledby", tabs[j].id);
          p.tabIndex = 0;
        } else {
          p.removeAttribute("role");
          p.removeAttribute("aria-labelledby");
          p.removeAttribute("tabindex");
        }
        [tabs[j], heads[j]].forEach(function (b) {
          if (on || !events[j]) { b.removeAttribute("data-umami-event"); } else { b.setAttribute("data-umami-event", events[j]); }
        });
      }
    }
    function focus(el) {
      try { el.focus({ preventScroll: true }); } catch (err) { el.focus(); }
    }
    function which(el) { return Math.max(tabs.indexOf(el), heads.indexOf(el), panels.indexOf(el)); }
    /* The layout changed (a turned tablet, a zoom): the control that had the focus is not shown any more,
       so the focus goes to the one for the same service. The browser may have taken the focus away
       already, when it hid the control: lost remembers which one that was. */
    var lost = -1;
    list.parentNode.addEventListener("focusout", function (e) {
      var k = which(e.target);
      lost = k >= 0 && !e.relatedTarget && !e.target.getClientRects().length ? k : -1;
    });
    list.parentNode.addEventListener("focusin", function () { lost = -1; });
    /* Whether the pane is on screen. An observer reports after the layout change that calls mode(), so
       there it still says where the reader was before. */
    var near = true;
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (es) { near = es[es.length - 1].isIntersecting; }).observe(list.parentNode);
    }
    function mode() {
      var a = document.activeElement, k = which(a);
      if (k < 0 && (!a || a === document.body)) { k = lost; }
      lost = -1;
      wide = !mq || mq.matches;
      if (wide && cur < 0) { cur = k >= 0 ? k : 0; }
      render();
      /* The page reflows a long way: a plain focus brings the control into view with it, for a reader at
         the pane. One who has scrolled away, with any input, stays where they are, and Tab goes on from it. */
      if (k >= 0) {
        var to = wide ? tabs[cur] : heads[k];
        if (near) { to.focus(); } else { focus(to); }
      }
    }
    if (mq && mq.addEventListener) { mq.addEventListener("change", mode); } else if (mq && mq.addListener) { mq.addListener(mode); }
    tabs.forEach(function (b, n) {
      b.addEventListener("click", function () { moved = true; cur = n; render(); });
      /* An arrow opens the next service with a click, so it is counted like one. */
      b.addEventListener("keydown", function (e) {
        var k = e.key, m = -1, last = tabs.length - 1;
        /* With Alt, Ctrl or Cmd it is the browser's (Alt+Left is Back): leave it alone. */
        if (e.altKey || e.ctrlKey || e.metaKey) { return; }
        if (k === "ArrowRight") { m = n === last ? 0 : n + 1; }
        else if (k === "ArrowLeft") { m = n === 0 ? last : n - 1; }
        else if (k === "Home") { m = 0; }
        else if (k === "End") { m = last; }
        if (m < 0) { return; }
        e.preventDefault();
        tabs[m].focus();
        tabs[m].click();
      });
    });
    /* A header opens its service and closes the one that was open. Closing one above it would pull the
       header up the page: keep it where the reader tapped it. */
    heads.forEach(function (b, n) {
      b.addEventListener("click", function () {
        var top = b.getBoundingClientRect().top;
        moved = true;
        cur = cur === n ? -1 : n;
        render();
        var d = b.getBoundingClientRect().top - top;
        if (d) { jump(window.pageYOffset + d); }
      });
    });
    function jump(y) {
      try { window.scrollTo({ top: y, left: window.pageXOffset, behavior: "instant" }); }
      catch (err) { window.scrollTo(window.pageXOffset, y); }
    }
    function find(id) {
      for (var j = 0; j < panels.length; j++) { if (panels[j].id === id) { return j; } }
      return -1;
    }
    /* A link to one service (the problems section's "How I help", a shared link) opens it and shows the
       tabs, or its header, at the top of the screen; with take, the focus goes there too. */
    function open(j, take) {
      cur = j;
      render();
      if (take) { focus(wide ? panels[j] : heads[j]); }
      (wide ? list : heads[j]).scrollIntoView();
    }
    /* Back and Forward return to an entry the reader has seen: only the service changes, and the page goes
       back where the reader was. With the browser's Navigation API the page knows Back and Forward from a
       followed link, and notes, in memory, where the reader left each entry and what they had focused there
       (the browser may keep only where a service's address first landed). Without it, a
       link the reader followed is told from Back or Forward by the click just before it, and the browser
       keeps the place. Nothing is stored. */
    var hist = window.navigation && window.navigation.currentEntry ? window.navigation : null;
    var places = {}, froms = {}, back = false, clicked = false;
    function entry() { return hist && hist.currentEntry ? hist.currentEntry.key : ""; }
    function end() { return list.parentNode.getBoundingClientRect().bottom + window.pageYOffset; }
    if (hist && hist.addEventListener) {
      hist.addEventListener("navigate", function (e) {
        var a = document.activeElement, d = e.destination, j = find(location.hash.slice(1));
        /* The latest navigation's, kept until the next one: Back pressed twice before the first hashchange
           gives two hashchanges after both, and each must see a return. */
        back = e.navigationType === "traverse";
        /* Every entry, a service's or not, and where the pane ended too: a service opened, closed or changed
           since then moves what is under it. */
        places[entry()] = [window.pageYOffset, end()];
        /* Not a link in the sticky header: it is on screen at every place, but Tab goes on from it at the
           top of the page. */
        if (a && a !== document.body && !(a.closest && a.closest(".site-header"))) { froms[entry()] = a; }
        /* Back or Forward to a service's entry: show that service now, before the browser puts back the place
           it kept, a place in the page with that service open. Opened after it (at hashchange, which can come
           a frame later on a slow phone), it would push that place a whole panel down. */
        var t = back && d && d.sameDocument ? find(d.url.split("#")[1] || "") : -1;
        if (t >= 0 && t !== cur) { cur = t; render(); end(); }
        /* The address the page is on, once more (typed, or a bookmark): no hashchange follows, so open its
           service here, as a click on the same link does. */
        if (!back && j >= 0 && d && d.sameDocument && d.url === location.href) {
          setTimeout(function () { open(j, true); }, 0);
        }
      });
    }
    /* The last control that ends above the top of the view (under the sticky header), in the page's order:
       Tab goes on from it to the first one the reader sees, even one cut by the header. The header's own
       controls count, so at the top of the page Tab goes into the page; the closed menu's links keep their
       boxes but are not shown. */
    function above() {
      var hd = document.querySelector(".site-header"), top = hd ? hd.getBoundingClientRect().bottom : 0, last = null;
      var q = "a[href], button, summary, input, select, textarea, [tabindex]", all = document.querySelectorAll(q);
      for (var i = 0; i < all.length; i++) {
        var c = all[i], r;
        if (c.tabIndex < 0 || !c.getClientRects().length || (c.checkVisibility && !c.checkVisibility())) { continue; }
        r = c.getBoundingClientRect();
        /* One that crosses the line and holds others (the open panel) is passed into: what is in view is inside it. */
        if (r.bottom > top && !(r.top < top && c.querySelector(q))) { break; }
        last = c;
      }
      return last;
    }
    function restore(k) {
      var p = places[k], el = froms[k];
      /* After a reload the page has no notes: the place is the browser's, and only where Tab starts is set. */
      if (p) {
        var y = p[0] + (p[0] + window.innerHeight / 2 > p[1] ? end() - p[1] : 0);
        jump(y);
        /* A smooth scroll still running when Back was pressed would carry the page on: once more after it. */
        if (window.requestAnimationFrame) {
          requestAnimationFrame(function () {
            requestAnimationFrame(function () { if (entry() === k) { jump(y); } });
          });
        }
      }
      /* The browser starts Tab from the service's panel, or the top of the page: start it from what the
         reader last focused here, or else from the last control above what they see. */
      function start() {
        var r = el && el.isConnected && el.getClientRects().length ? el.getBoundingClientRect() : null;
        var to = r && r.bottom > 0 && r.top < window.innerHeight ? el : above();
        if (to) { focus(to); to.blur(); }
      }
      start();
      /* With nothing noted (after a reload) the browser restores the place itself, smoothly when motion is
         allowed, and after this event: once more where that scroll ends, unless the reader has moved on. */
      if (!p && "onscrollend" in window) {
        var t, again = function () {
          var a = document.activeElement;
          window.removeEventListener("scrollend", again);
          clearTimeout(t);
          if (entry() === k && (!a || a === document.body)) { start(); }
        };
        window.addEventListener("scrollend", again);
        t = setTimeout(function () { window.removeEventListener("scrollend", again); }, 1500);
      }
    }
    var nav = window.performance && performance.getEntriesByType ? performance.getEntriesByType("navigation")[0] : null;
    var first = find(location.hash.slice(1));
    if (first >= 0 && !(nav && (nav.type === "reload" || nav.type === "back_forward"))) {
      open(first);
      /* Images above may still move the page until it has loaded: open it once more then, unless the
         reader has scrolled, typed, picked a service or moved the focus out of the pane since (assistive
         technology can move it with no key the page sees). That scroll moves where Tab starts to the tabs,
         or the header: with nothing focused, put it back on the panel at every width, so that Shift+Tab
         reaches the service's own control (the focusin below takes the focus away again at once). */
      ["wheel", "touchstart", "keydown", "pointerdown"].forEach(function (t) {
        window.addEventListener(t, function () { moved = true; }, { capture: true, passive: true });
      });
      window.addEventListener("load", function () {
        var j = find(location.hash.slice(1)), a = document.activeElement;
        if (moved || j < 0 || (a && a !== document.body && !list.parentNode.contains(a))) { return; }
        open(j);
        if (!a || a === document.body) {
          if (!wide) { panels[j].tabIndex = -1; }
          focus(panels[j]);
          if (!wide) { panels[j].removeAttribute("tabindex"); }
        }
      });
      /* The browser focuses the named panel as it goes there; before any key or click that would draw a
         keyboard ring around it. Tab still goes on from the panel. */
      list.parentNode.addEventListener("focusin", function (e) {
        if (!moved && panels.indexOf(e.target) >= 0) { e.target.blur(); }
      });
    } else {
      /* A reload or Back keeps the place the browser restores; the named service is still the open one. */
      if (first >= 0) { cur = first; }
      mode();
    }
    window.addEventListener("hashchange", function () {
      var j = find(location.hash.slice(1)), k = entry(), was = hist ? back : !clicked;
      clicked = false;
      /* Back to an entry with no service (the page's own address, a section): the service stays, and the
         page goes back where the reader was. */
      if (j < 0) {
        if (hist && was) { restore(k); }
        return;
      }
      if (was) {
        cur = j;
        render();
        restore(k);
        return;
      }
      open(j);
    });
    document.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) { return; }
      var a = e.target && e.target.closest ? e.target.closest("a[href^='#svc-']") : null;
      var j = a ? find(a.getAttribute("href").slice(1)) : -1;
      if (j < 0) { return; }
      if (a.getAttribute("href") !== location.hash) {
        /* The browser follows the link (so Back returns here) to the service, shown now; hashchange then
           brings the tabs, or the header, into view. */
        clicked = true;
        cur = j;
        render();
        return;
      }
      /* The same address again would not scroll the page back: open it here, and move the focus there
         as the link would. */
      e.preventDefault();
      open(j, true);
    });
  }
  /* Start when the page has been read, before the deferred analytics script runs: DOMContentLoaded waits
     for it, and a slow one would leave every panel showing, then fold them under the reader. */
  if (document.readyState !== "loading") { init(); } else {
    document.addEventListener("readystatechange", function go() {
      if (document.readyState === "loading") { return; }
      document.removeEventListener("readystatechange", go);
      init();
    });
  }
})();
"""
