"""Analytics attributes for the site, read from src/analytics/taxonomy.json.

Every data-umami-event attribute on the site is written by this module, so every
event name, property and value comes from the taxonomy and nothing is hand-typed.
build_frameworks.py uses it for the pages it generates and to tag index.html.

Python 3 standard library only.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parent.parent
ANALYTICS = ROOT / "src" / "analytics"
SLUG = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")
# The page property: the path a click happened on, as the site serves it ("/", "/about/", "/frameworks/x").
PAGE_PATH = re.compile(r"^/(?:[a-z0-9-]+/?)*$")
NEW_TAB = ' target="_blank" rel="noopener"'
NEW_TAB_NOTE = '<span class="sr-only"> (opens in a new tab)</span>'
KITS_BEGIN = "<!-- generated: kits (tools/build_frameworks.py) -->"
KITS_END = "<!-- /generated: kits -->"

# Where a link sits on the homepage, by the id of its section, and the location value it reports.
HOME_LOCATIONS = {
    "header": "nav",
    "top": "hero",
    "start-band": "hero",
    "method": "method",
    "frameworks": "frameworks",
    "services": "services",
    "who": "who",
    "problems": "problems",
    "products": "products",
    "faq": "faq",
    "contact": "contact",
    "footer": "footer",
}


class Taxonomy:
    def __init__(self) -> None:
        tax = json.loads((ANALYTICS / "taxonomy.json").read_text(encoding="utf-8"))
        ends = json.loads((ANALYTICS / "endpoints.json").read_text(encoding="utf-8"))
        self.tax = tax
        self.problems = [p["slug"] for p in tax["problems"]]
        self.events = tax["events"]
        self.frameworks = {f["slug"]: f["problem"] for f in tax["frameworks"]}
        # The AI Launch Playbook is a framework for analytics; its source is src/start, not src/frameworks.
        self.playbooks = {f["slug"] for f in tax["frameworks"] if f.get("kind") == "playbook"}
        self.services = {s["slug"]: s for s in tax["services"]}
        self.service_by_name = {s["name"]: s for s in tax["services"]}
        self.kits = tax["kits"]
        self.buyers = list(tax["buyers"])
        self.allowed = {
            "problem": set(self.problems),
            "framework": set(self.frameworks),
            "location": set(tax["locations"]),
            "action": set(tax["actions"]),
            "service": set(self.services),
            "kit": {k["slug"] for k in self.kits},
            "buyer": set(self.buyers),
            "prompt": set(tax["prompts"]),
            "phase": set(tax["phases"]),
        }
        self.umami_src = ends["umami_script_src"]
        self.umami_id = ends["umami_website_id"]
        self.umami_domains = ends["umami_domains"]
        self.tally = ends["tally_form_url"]
        self.calcom = ends["calcom_url"]
        for k in self.kits:
            self.need(k["problem"] in self.allowed["problem"], f"kit {k['slug']}: unknown problem")
        for s in self.services.values():
            self.need(s["problem"] in self.allowed["problem"], f"service {s['slug']}: unknown problem")
        for f, p in self.frameworks.items():
            self.need(p in self.allowed["problem"], f"framework {f}: unknown problem")
        for b in self.buyers:
            self.need(f"for-{b}" in tax["cta_targets"], f"buyer {b}: no cta target for-{b}")

    @staticmethod
    def need(ok: bool, why: str) -> None:
        if not ok:
            raise SystemExit("taxonomy: " + why)

    def props(self, event: str, **props: str) -> list[tuple[str, str]]:
        """The checked (name, value) pairs for one event, data-umami-event first."""
        self.need(event in self.events, f"unknown event {event!r}")
        spec = self.events[event]
        order = spec["required"] + spec["optional"]
        for name in spec["required"]:
            self.need(bool(props.get(name)), f"{event}: missing {name}")
        for name, value in props.items():
            self.need(name in order, f"{event}: unknown property {name!r}")
            if name == "page":
                self.need(bool(PAGE_PATH.match(value)), f"{event}.page: {value!r} is not a site path")
                continue
            self.need(bool(SLUG.match(value)), f"{event}.{name}: {value!r} is not a lowercase slug")
            if name == "target":
                pool = self.tax["outbound_targets"] if event == "outbound_click" else self.tax["cta_targets"]
                self.need(value in pool, f"{event}.target: {value!r} not listed")
            elif name in self.allowed:
                self.need(value in self.allowed[name], f"{event}.{name}: {value!r} not listed")
        pairs = [("data-umami-event", event)]
        pairs += [(f"data-umami-event-{n}", props[n]) for n in order if props.get(n)]
        return pairs

    def attrs(self, event: str, **props: str) -> str:
        return "".join(f' {k}="{html.escape(v)}"' for k, v in self.props(event, **props))

    def tally_url(self, intent: str, item: str, problem: str, page: str) -> str:
        self.need(problem in self.allowed["problem"], f"tally link: unknown problem {problem!r}")
        query = urlencode(
            {"intent": intent, "item": item, "problem_area": problem, "page": page},
            quote_via=quote, safe="",
        )
        return f"{self.tally}?{query}"

    def problem_form_url(self, page: str) -> str:
        """The form for a reader not ready for a call: intent=problem, and the page they came from as both
        source and page (the form keeps page in a hidden field today)."""
        self.need(bool(PAGE_PATH.match(page)), f"problem form link: {page!r} is not a site path")
        query = urlencode({"intent": "problem", "source": page, "page": page}, quote_via=quote, safe="")
        return f"{self.tally}?{query}"

    def umami_tag(self) -> str:
        return (
            f'<script defer src="{html.escape(self.umami_src)}" data-website-id="{html.escape(self.umami_id)}"'
            f' data-domains="{html.escape(self.umami_domains)}"></script>'
        )

    def buyer_path(self, slug: str) -> str:
        """Where a buyer page is served."""
        self.need(slug in self.allowed["buyer"], f"buyer {slug!r} not in the taxonomy")
        return f"/for/{slug}/"

    def framework_problem(self, slug: str) -> str:
        self.need(slug in self.frameworks, f"framework {slug!r} not in the taxonomy")
        return self.frameworks[slug]


# ---------- The Umami tag in a hand-written page ----------

def with_umami(page: str, tax: Taxonomy) -> str:
    """The page with exactly one Umami tag, on the line after its stylesheet link."""
    page = re.sub(r'<script defer src="[^"]*" data-website-id="[^"]*"[^>]*></script>\n', "", page)
    m = re.search(r'<link rel="stylesheet" href="[^"]*">\n', page)
    if not m:
        raise SystemExit("no stylesheet link to put the Umami tag after")
    return page[: m.end()] + tax.umami_tag() + "\n" + page[m.end():]


# ---------- The homepage ----------

def kits_html(tax: Taxonomy) -> str:
    cards = []
    for k in tax.kits:
        href = tax.tally_url("waitlist", k["slug"], k["problem"], "/")
        cards.append(
            '<li class="card reveal">\n'
            '<p class="card-badge"><span class="badge">Coming soon</span></p>\n'
            f'<h4>{html.escape(k["name"], quote=False)}</h4>\n'
            f'<p>{html.escape(k["text"], quote=False)}</p>\n'
            f'<p class="kit-join"><a class="text-link" href="{html.escape(href)}"{NEW_TAB}'
            f'{tax.attrs("waitlist_click", kit=k["slug"], problem=k["problem"])}>Join the waitlist'
            f'{NEW_TAB_NOTE}&nbsp;<span class="arrow" aria-hidden="true">&rarr;</span></a></p>\n'
            "</li>"
        )
    title = html.escape(tax.tax["kits_title"], quote=False)
    line = html.escape(tax.tax["kits_line"], quote=False)
    return (
        f'{KITS_BEGIN}\n<h3 class="subhead" id="kits-title">{title}</h3>\n'
        '<ul class="grid cols-4 kits" aria-labelledby="kits-title">\n' + "\n".join(cards) + "\n</ul>\n"
        f'<p class="kits-line">{line}</p>\n{KITS_END}'
    )


ATTR = re.compile(r'\s([a-zA-Z][\w-]*)(?:="([^"]*)")?')


def _regions(page: str) -> list[tuple[int, int, str]]:
    out = []
    for m in re.finditer(r'<header class="site-header">.*?</header>', page, re.S):
        out.append((m.start(), m.end(), "header"))
    for m in re.finditer(r'<section\b[^>]*\sid="([^"]+)"[^>]*>.*?</section>', page, re.S):
        out.append((m.start(), m.end(), m.group(1)))
    for m in re.finditer(r"<footer>.*?</footer>", page, re.S):
        out.append((m.start(), m.end(), "footer"))
    return out


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def tag_home(page: str, tax: Taxonomy, framework_paths: dict[str, str]) -> tuple[str, list[dict]]:
    """index.html with the kits block written and every link tagged from the taxonomy.

    Returns the page and one record per link: where it is, its text, its href, and
    either the event and properties it carries or why it carries none.
    """
    b, e = page.find(KITS_BEGIN), page.find(KITS_END)
    if b < 0 or e < b:
        raise SystemExit("index.html: kits markers missing")
    page = page[:b] + kits_html(tax) + page[e + len(KITS_END):]
    page = with_umami(page, tax)
    kits_span = (page.find(KITS_BEGIN), page.find(KITS_END))
    regions = _regions(page)
    records: list[dict] = []
    out, last = [], 0
    for m in re.finditer(r"<a\s[^>]*>", page):
        start = m.start()
        close = page.find("</a>", m.end())
        text = _text(page[m.end():close])
        where = next((r for (s, t, r) in regions if s <= start < t), "")
        location = HOME_LOCATIONS.get(where)
        attrs = [(k, v) for k, v in ATTR.findall(m.group(0)[2:-1])]
        href = html.unescape(dict(attrs).get("href", ""))
        rec = {"page": "index.html", "section": where, "text": text, "href": href}
        records.append(rec)
        if kits_span[0] <= start < kits_span[1]:
            props = dict(re.findall(r'data-umami-event-([\w-]+)="([^"]*)"', m.group(0)))
            rec.update(event="waitlist_click", props=props)
            continue
        keep = [(k, v) for k, v in attrs if not k.startswith("data-umami-event")]
        new_tab = href == tax.calcom or href.startswith(tax.tally)
        if new_tab:
            keep = [(k, v) for k, v in keep if k not in ("target", "rel")]
        cls = dict(attrs).get("class", "")
        event, props, reason = _classify(href, cls, where, location, page, start, tax, framework_paths)
        tag = "<a" + "".join(f' {k}="{v}"' if v is not None and v != "" else f" {k}" for k, v in keep)
        if new_tab:
            tag += NEW_TAB
        if event:
            tag += tax.attrs(event, **props)
            rec.update(event=event, props=props)
        else:
            rec.update(event=None, reason=reason)
        tag += ">"
        out.append(page[last:start] + tag)
        last = m.end()
    out.append(page[last:])
    return _tag_toggles("".join(out), tax, records), records


def _tag_toggles(page: str, tax: Taxonomy, records: list[dict]) -> str:
    """Each problem tile's Read more summary reports more_toggle with the tile's problem (Umami counts the
    click that opens a tile and the one that closes it). A tile without a disclosure carries nothing."""
    span = [(s, t) for (s, t, r) in _regions(page) if r == "problems"]
    if len(span) != 1:
        raise SystemExit("index.html: one problems section expected")
    s, t = span[0]
    out, last = [], 0
    for m in re.finditer(r'<details class="more">\s*<summary\b[^>]*>', page[s:t]):
        start = s + m.start()
        card = page.rfind('<li class="card', s, start)
        cm = re.match(r'<li class="card[^"]*" data-problem="([^"]+)"', page[card:]) if card >= 0 else None
        if not cm or cm.group(1) not in tax.allowed["problem"] or page.find("</li>", card) < start:
            raise SystemExit("index.html: a Read more outside a card with a known data-problem")
        close = page.find("</summary>", s + m.end())
        text = _text(page[s + m.end():close])
        if text != "Read more" or "<" in page[s + m.end():close]:
            raise SystemExit("index.html: a problem tile's summary must be the plain text Read more")
        summary = page.rfind("<summary", start, s + m.end())
        props = {"location": "problems", "problem": cm.group(1)}
        out.append(page[last:summary] + "<summary" + tax.attrs("more_toggle", **props) + ">")
        last = s + m.end()
        records.append({"page": "index.html", "section": "problems", "text": text, "href": "",
                        "event": "more_toggle", "props": props})
    out.append(page[last:])
    return "".join(out)


def _classify(href, cls, where, location, page, start, tax, framework_paths):
    """(event, props, reason) for one homepage link."""
    by_path = {p: s for s, p in framework_paths.items()}
    service = None
    if where == "services":
        # A link inside a plan card speaks for that service; one under the cards (the booking line) does not.
        art = page.rfind('<article class="card', 0, start)
        if art >= 0 and page.find("</article>", art) > start:
            h3 = re.search(r"<h3[^>]*>(.*?)</h3>", page[art:start], re.S)
            name = _text(h3.group(1)) if h3 else ""
            if name not in tax.service_by_name:
                raise SystemExit(f"index.html: service card {name!r} is not in the taxonomy")
            service = tax.service_by_name[name]
    if "skip" in cls.split():
        return None, {}, "skip link for keyboard users; not a choice about content"
    if href.startswith(tax.tally):
        if href != tax.problem_form_url("/") or not location:
            raise SystemExit("index.html: a Tally link outside the kits block that is not the problem form")
        return "problem_form", {"location": location}, ""
    problem = None
    if where == "problems":
        card = page.rfind('<li class="card', 0, start)
        m = re.match(r'<li class="card[^"]*" data-problem="([^"]+)"', page[card:]) if card >= 0 else None
        if not m or m.group(1) not in tax.allowed["problem"] or page.find("</li>", card) < start:
            raise SystemExit("index.html: a problems-section link outside a card with a known data-problem")
        problem = m.group(1)
    if href == tax.calcom:
        if service:
            return "service_interest", {"service": service["slug"], "problem": service["problem"], "action": "book"}, ""
        if problem:
            return "book_click", {"location": location, "problem": problem}, ""
        if not location:
            raise SystemExit(f"index.html: booking link in section {where!r} has no location value")
        return "book_click", {"location": location}, ""
    if href.startswith("mailto:"):
        if not location:
            raise SystemExit(f"index.html: email link in section {where!r} has no location value")
        return "email_click", {"location": location}, ""
    if href.startswith("https://www.linkedin.com/"):
        return "outbound_click", {"target": "linkedin"}, ""
    if href.startswith(("https://", "http://")):
        return "outbound_click", {"target": "reference"}, ""
    if href == "/start/" and where == "frameworks":
        # The playbook's card among the frameworks opens it as a framework; elsewhere /start/ is a call to action.
        return "framework_open", {"framework": "ai-launch-playbook", "problem": tax.framework_problem("ai-launch-playbook"),
                                  "location": location}, ""
    if href in by_path:
        fw = by_path[href]
        if service:
            return "service_interest", {"service": service["slug"], "problem": service["problem"], "action": "framework"}, ""
        # In the problems section a framework link reports the card's problem: the card is what the reader chose.
        return "framework_open", {"framework": fw, "problem": problem or tax.framework_problem(fw), "location": location}, ""
    if href.startswith("#svc-") and "svc-tab" in cls.split():
        # A tab of the services pane: which service the reader opened.
        if where != "services" or href[5:] not in tax.services:
            raise SystemExit(f"index.html: service tab {href!r} outside the services pane or not a service")
        return "service_tab", {"service": href[5:], "location": location}, ""
    if href.startswith("#"):
        if "btn" in cls.split() and location:
            return "cta_click", {"location": location, "target": href[1:]}, ""
        return None, {}, "jump to a section of the same page"
    targets = {"/frameworks/": "hub", "/privacy": "privacy", "/about/": "about", "/start/": "start",
               "/assistant/": "assistant"}
    targets.update({tax.buyer_path(b): f"for-{b}" for b in tax.buyers})
    target = targets.get(href)
    if target and location:
        return "cta_click", {"location": location, "target": target}, ""
    if target and target.startswith("for-"):
        raise SystemExit(f"index.html: buyer page link in section {where!r} has no location value")
    if target:
        return None, {}, f"no location value fits the {where!r} section (internal tools note)"
    raise SystemExit(f"index.html: no rule for link {href!r}")


def tag_page(fragment: str, tax: Taxonomy, framework_paths: dict[str, str], location: str) -> str:
    """A hand-written page's content (not its header or footer) with every link tagged from the taxonomy.

    The rules are the homepage's, with one location for the whole page: a booking link reports
    book_click, a framework link framework_open, an outside link outbound_click; links to another
    page of the site or to a part of this one carry nothing. A Tally link is refused."""
    by_path = {p: s for s, p in framework_paths.items()}
    out, last = [], 0
    for m in re.finditer(r"<a\s[^>]*>", fragment):
        attrs = [(k, v) for k, v in ATTR.findall(m.group(0)[2:-1]) if not k.startswith("data-umami-event")]
        href = html.unescape(dict(attrs).get("href", ""))
        new_tab = href == tax.calcom
        if href.startswith(tax.tally):
            raise SystemExit(f"{location} page: a Tally link")
        if new_tab:
            attrs = [(k, v) for k, v in attrs if k not in ("target", "rel")]
            close = fragment.find("</a>", m.end())
            if NEW_TAB_NOTE not in fragment[m.end():close]:
                raise SystemExit(f"{location} page: a booking link without the new-tab note")
        if href == tax.calcom:
            event, props = "book_click", {"location": location}
        elif href.startswith("mailto:"):
            event, props = "email_click", {"location": location}
        elif href.startswith("https://www.linkedin.com/"):
            event, props = "outbound_click", {"target": "linkedin"}
        elif href.startswith(("https://", "http://")):
            event, props = "outbound_click", {"target": "reference"}
        elif href in by_path:
            fw = by_path[href]
            event, props = "framework_open", {"framework": fw, "problem": tax.framework_problem(fw), "location": location}
        else:
            event, props = None, {}
        tag = "<a" + "".join(f' {k}="{v}"' if v is not None and v != "" else f" {k}" for k, v in attrs)
        if new_tab:
            tag += NEW_TAB
        if event:
            tag += tax.attrs(event, **props)
        out.append(fragment[last:m.start()] + tag + ">")
        last = m.end()
    out.append(fragment[last:])
    return "".join(out)


# ---------- The page a click happened on ----------

def page_path(rel: str) -> str:
    """The path the site serves an output file at: index.html is /, about/index.html is /about/,
    frameworks/x.html is /frameworks/x (GitHub Pages serves a .html file without its extension)."""
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel[: -len(".html")]


def with_page(page: str, path: str, tax: Taxonomy) -> str:
    """Every conversion click on a page (an event that lists page as a property: booking, email, the forms
    and downloads) carries the page's path, so Umami can break each one down by the page it came from."""
    tax.need(bool(PAGE_PATH.match(path)), f"page {path!r} is not a site path")
    takes = {name for name, spec in tax.events.items() if "page" in spec["optional"]}

    def add(m: re.Match) -> str:
        tag = m.group(0)
        ev = re.search(r'\sdata-umami-event="([^"]+)"', tag)
        if not ev or ev.group(1) not in takes or "data-umami-event-page=" in tag:
            return tag
        return tag[:-1] + f' data-umami-event-page="{html.escape(path)}">'

    return re.sub(r"<a\s[^>]*>", add, page)

