#!/usr/bin/env python3
"""Build the free framework pages, their Markdown downloads, the hub, the buyer
pages, and the analytics tags of every page.

The single source of truth is src/frameworks/<slug>.json (one per framework)
plus src/frameworks/hub.json, src/buyers/<slug>.json (one per buyer page, served
at /for/<slug>/), and src/analytics/ for analytics (tools/tracking.py).
The header, the contact address and the footer line are taken from index.html,
so the pages match the homepage. index.html and 404.html are hand-written; this
script only puts the Umami tag in them.

    python3 tools/build_frameworks.py          write every output into the repo
    python3 tools/build_frameworks.py --check  rebuild into a temp dir and exit 1
                                               if any committed output differs

Python 3 standard library only.
"""

from __future__ import annotations

import datetime
import filecmp
import html
import json
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diagrams  # noqa: E402
from tracking import NEW_TAB, NEW_TAB_NOTE, Taxonomy, page_path, tag_home, tag_page, with_page, with_umami  # noqa: E402
import art  # noqa: E402
import services  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "frameworks"
BUYERS_SRC = ROOT / "src" / "buyers"
SITE = "https://summervillelabs.com"
DOWNLOADS = "downloads"
HUB_FILE = "frameworks/index.html"
DOWNLOADS_FILE = "downloads/index.html"

LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
LICENSE_TEXT = "Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com."
def license_html(tax: Taxonomy) -> str:
    return (
        f'Free to use and adapt under <a href="{LICENSE_URL}" rel="license noopener"'
        f'{tax.attrs("outbound_click", target="reference")}>CC BY 4.0</a>. '
        "Please keep this credit: Summerville Labs, summervillelabs.com."
    )


FAQ_TITLE = "Questions people ask"
ITEM_COLUMNS = {"check": "Check", "evidence": "Evidence", "owner": "Owner", "gate": "Gate"}
FURTHER_READING_NOTE = "Public references for background, not endorsements."
CHECKBOX_NOTE = "The checkboxes are for your own use on this page: nothing is saved or sent."
GET_LABEL = "Get the Claude-ready version"
GET_NOTE = (
    "Free. One short form unlocks every download: Markdown with evidence and status columns, "
    "ready for Claude or your tracker."
)
LENS_ORDER = ("Value", "People", "Process", "Data", "Architecture", "Technology")
OG_ALT = "Summerville Labs. Operations and delivery, built with AI."
BUYER_EYEBROW = "Who I work with"
BUYER_PROBLEMS_TITLE = "Where firms like yours start"
BUYER_OFFERS_TITLE = "Offers that fit"
BUYER_FREE_TITLE = "Start free"


def t(text: str) -> str:
    """Escape text content."""
    return html.escape(text, quote=False)


def a(text: str) -> str:
    """Escape an attribute value."""
    return html.escape(text, quote=True)


ARROW_R = '<span class="arrow" aria-hidden="true">&rarr;</span>'
ARROW_L = '<span class="arrow" aria-hidden="true">&larr;</span>'


# ---------- Sources ----------

def load() -> tuple[list[dict], dict]:
    hub = json.loads((SRC / "hub.json").read_text(encoding="utf-8"))
    frameworks = []
    for slug in hub["order"]:
        fw = json.loads((SRC / f"{slug}.json").read_text(encoding="utf-8"))
        if fw["slug"] != slug:
            raise SystemExit(f"{slug}.json holds slug {fw['slug']!r}")
        names = [lens["name"] for lens in fw["lenses"]]
        # own_lenses: a framework whose checks are not the six operations lenses (the TRAIGA
        # checklist, the policy template); its page has no lens diagram.
        if not fw.get("own_lenses") and tuple(names[:6]) != LENS_ORDER:
            raise SystemExit(f"{slug}: lenses out of order: {names}")
        check_optional(fw)
        frameworks.append(fw)
    extra = sorted(p.stem for p in SRC.glob("*.json") if p.stem not in hub["order"] and p.stem != "hub")
    if extra:
        raise SystemExit(f"JSON sources not listed in hub.json order: {extra}")
    return frameworks, hub


def check_optional(fw: dict) -> None:
    """The optional fields: faq, legal_note with law_source and last_reviewed, see_also."""
    slug = fw["slug"]
    for f in fw.get("faq", []):
        if set(f) != {"q", "a"} or not f["q"].strip() or not f["a"].strip():
            raise SystemExit(f"{slug}: each faq entry needs exactly a question q and an answer a")
    if "faq" in fw and not fw["faq"]:
        raise SystemExit(f"{slug}: faq is empty; leave it out instead")
    legal = [k for k in ("legal_note", "law_source", "last_reviewed") if k in fw]
    if legal and len(legal) != 3:
        raise SystemExit(f"{slug}: legal_note, law_source and last_reviewed go together, found {legal}")
    if legal:
        if not fw["law_source"]["url"].startswith("https://"):
            raise SystemExit(f"{slug}: law_source url must be https")
        datetime.date.fromisoformat(fw["last_reviewed"])
    if "see_also" in fw and set(fw["see_also"]) != {"before", "framework", "link_text", "after"}:
        raise SystemExit(f"{slug}: see_also needs before, framework, link_text and after")


def check_jsonld(rel: str, text: str) -> None:
    """Every JSON-LD block parses, and a FAQPage block says exactly what the page shows."""
    blocks = re.findall(r'<script type="application/ld\+json">\n(.*?)\n</script>', text, re.S)
    for raw in blocks:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            raise SystemExit(f"{rel}: JSON-LD does not parse: {e}")
        if data.get("@type") == "FAQPage":
            shown = re.findall(r"<details>\n<summary>(.*?)</summary>\n<p>(.*?)</p>\n</details>", text)
            listed = [(t(q["name"]), t(q["acceptedAnswer"]["text"])) for q in data["mainEntity"]]
            if shown != listed:
                raise SystemExit(f"{rel}: FAQPage JSON-LD differs from the questions on the page")


def homepage_parts(page: str) -> tuple[str, str, str]:
    """The site header (links pointed at the homepage), the contact address and the footer line."""
    m = re.search(r'<header class="site-header">.*?</header>', page, re.S)
    if not m:
        raise SystemExit("index.html: no site header found")

    def fix(link: re.Match) -> str:
        target = link.group(1)
        if target == "#top":
            return 'href="/"'
        if target == "#frameworks":
            return 'href="/frameworks/"'
        return f'href="/{target}"'

    header = re.sub(r'href="(#[^"]*)"', fix, m.group(0))
    emails = set(re.findall(r'href="mailto:([^"?]+)', page))
    if len(emails) != 1:
        raise SystemExit(f"index.html: expected one mailto address, found {len(emails)}")
    f = re.search(r"<footer>\s*<div class=\"wrap\">\s*(<p>.*?</p>)", page, re.S)
    if not f:
        raise SystemExit("index.html: no footer line found")
    return header, emails.pop(), f.group(1)


# ---------- HTML ----------

def head(title: str, description: str, canonical: str, tax: Taxonomy, noindex: bool = False,
         extra: str = "") -> str:
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{t(title)}</title>
<meta name="description" content="{a(description)}">
<meta name="author" content="Evan Summerville">
<meta name="theme-color" content="#0a111e">
<link rel="canonical" href="{a(canonical)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Summerville Labs">
<meta property="og:title" content="{a(title)}">
<meta property="og:description" content="{a(description)}">
<meta property="og:url" content="{a(canonical)}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{OG_ALT}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a(title)}">
<meta name="twitter:description" content="{a(description)}">
<meta name="twitter:image" content="{SITE}/og.png">
<meta name="twitter:image:alt" content="{OG_ALT}">
<link rel="stylesheet" href="/style.css">
{extra}{tax.umami_tag()}
</head>
"""


def page_shell(body_class: str, header: str, content: str, footer_line: str, script: str = "") -> str:
    script = f"<script>\n{script}</script>\n" if script else ""
    return f"""<body class="landing fw {body_class}">
<a class="skip" href="#main">Skip to content</a>

{header}

<main id="main">
<div class="wrap fw-wrap">
{content}
</div>
</main>

<footer>
<div class="wrap">
{footer_line}
</div>
</footer>
{script}</body>
</html>
"""


def block(block_id: str, title: str, inner: str, extra_class: str = "") -> str:
    cls = "fw-block" + (" " + extra_class if extra_class else "")
    return (
        f'<section class="{cls}" id="{block_id}" aria-labelledby="{block_id}-title">\n'
        f'<h2 id="{block_id}-title">{t(title)}</h2>\n{inner}\n</section>'
    )


def labelled_list(entries: list[dict], tag: str = "ul", cls: str = "fw-rules") -> str:
    rows = []
    for e in entries:
        text = f" {t(e['text'])}" if e["text"] else ""
        rows.append(f"<li><strong>{t(e['label'])}:</strong>{text}</li>")
    return f'<{tag} class="{cls}">\n' + "\n".join(rows) + f"\n</{tag}>"


def split(text: str, figure: str) -> str:
    """Copy and its diagram side by side on wide screens, stacked on narrow ones."""
    return f'<div class="fw-split">\n<div class="fw-split-text">\n{text}\n</div>\n{figure}\n</div>'


def structure_html(fw: dict) -> list[str]:
    out = []
    for i, s in enumerate(fw.get("structure", [])):
        sid = re.sub(r"[^a-z0-9]+", "-", s["title"].lower()).strip("-")
        if s["type"] in ("tiers", "phases"):
            items = []
            for e in s["entries"]:
                text = f"<dd>{t(e['text'])}</dd>" if e["text"] else ""
                items.append(f'<div class="fw-tier"><dt>{t(e["label"])}</dt>{text}</div>')
            inner = '<dl class="fw-tiers">\n' + "\n".join(items) + "\n</dl>"
            inner = split(inner, diagrams.d3_tiers(fw) if s["type"] == "tiers" else diagrams.d6_phases(fw))
        elif s["type"] == "table":
            cols = s["columns"]
            headrow = "".join(f'<th scope="col">{t(c)}</th>' for c in cols)
            body = []
            for r in s["rows"]:
                cells = f'<th scope="row" data-label="{a(cols[0])}">{t(r[0])}</th>' + "".join(
                    f'<td data-label="{a(c)}">{t(v)}</td>' for c, v in zip(cols[1:], r[1:])
                )
                body.append(f"<tr>{cells}</tr>")
            inner = (
                f'<table class="fw-table fw-plain" aria-labelledby="{sid}-title">\n'
                f"<thead><tr>{headrow}</tr></thead>\n<tbody>\n" + "\n".join(body) + "\n</tbody>\n</table>"
            )
        elif s["type"] == "worksheet":
            body = []
            for n, line in enumerate(s["lines"], 1):
                label = t(line["label"]) + (":" if line["text"] else "")
                text = f" {t(line['text'])}" if line["text"] else ""
                body.append(
                    f'<tr><td class="fw-n">{n}</td><td class="fw-line"><strong>{label}</strong>{text}</td>'
                    f'<td class="fw-blank" data-label="Your answer"></td></tr>'
                )
            inner = (
                f'<table class="fw-table fw-worksheet" aria-labelledby="{sid}-title">\n'
                '<thead><tr><th scope="col">#</th><th scope="col">Line</th><th scope="col">Your answer</th></tr></thead>\n'
                "<tbody>\n" + "\n".join(body) + "\n</tbody>\n</table>"
            )
        elif s["type"] == "formula":
            inner = (
                f'<p class="fw-formula">{t(s["formula"])}</p>\n'
                f'<p><strong>{t(s["example_label"])}:</strong> {t(s["example"])}</p>'
            )
        else:
            raise SystemExit(f"{fw['slug']}: unknown structure type {s['type']!r}")
        out.append(block(sid, s["title"], inner))
    return out


def item_columns(fw: dict) -> dict[str, str]:
    """The lens table's column names: the defaults, or the framework's own (item_columns)."""
    cols = dict(ITEM_COLUMNS)
    cols.update(fw.get("item_columns", {}))
    if set(cols) != set(ITEM_COLUMNS):
        raise SystemExit(f"{fw['slug']}: item_columns may only rename {sorted(ITEM_COLUMNS)}")
    return cols


def lens_html(fw: dict, lens: dict) -> str:
    lid = "lens-" + re.sub(r"[^a-z0-9]+", "-", lens["name"].lower()).strip("-")
    stage = fw["stage_label"]
    col = item_columns(fw)
    rows = []
    for it in lens["items"]:
        cb = f"cb-{it['id']}"
        gate_cls = "gate-" + re.sub(r"[^a-z]+", "-", it["gate"].lower())
        rows.append(
            "<tr>"
            f'<th scope="row" class="fw-id"><input type="checkbox" class="fw-cb" id="{cb}">'
            f'<span class="fw-box" aria-hidden="true"></span>{t(it["id"])}</th>'
            f'<td class="fw-check"><label for="{cb}">{t(it["check"])}</label></td>'
            f'<td data-label="{a(col["evidence"])}">{t(it["evidence"])}</td>'
            f'<td data-label="{a(col["owner"])}">{t(it["owner"])}</td>'
            f'<td data-label="{a(col["gate"])}" class="{gate_cls}">{t(it["gate"])}</td>'
            f'<td data-label="{a(stage)}">{t(it["stage"])}</td>'
            "</tr>"
        )
    note = f'\n<p class="fw-note">{t(lens["note"])}</p>' if lens.get("note") else ""
    return (
        f'<h3 id="{lid}">{t(lens["name"])}</h3>{note}\n'
        f'<table class="fw-table fw-items" aria-labelledby="{lid}">\n'
        f'<thead><tr><th scope="col">ID</th><th scope="col">{t(col["check"])}</th>'
        f'<th scope="col">{t(col["evidence"])}</th>'
        f'<th scope="col">{t(col["owner"])}</th><th scope="col">{t(col["gate"])}</th>'
        f'<th scope="col">{t(stage)}</th></tr></thead>\n'
        "<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>"
    )


def reviewed(fw: dict) -> str:
    """last_reviewed (YYYY-MM-DD) as words, e.g. December 4, 2026."""
    d = datetime.date.fromisoformat(fw["last_reviewed"])
    return f"{d:%B} {d.day}, {d.year}"


def legal_html(fw: dict, tax: Taxonomy) -> str:
    """The not-legal-advice line, and the law's official text with the date it was last read.
    Only for a framework that has legal_note; it must then have law_source and last_reviewed."""
    if not fw.get("legal_note"):
        return ""
    src = fw["law_source"]
    return (
        f'<p class="fw-legal"><strong>{t(fw["legal_note"])}</strong></p>\n'
        f'<p class="fw-source">Source: <a href="{a(src["url"])}" rel="noopener"'
        f'{tax.attrs("outbound_click", target="reference")}>{t(src["label"])}</a>. '
        f'Last reviewed: <time datetime="{a(fw["last_reviewed"])}">{reviewed(fw)}</time>.</p>\n'
    )


def faq_html(fw: dict) -> str:
    """Questions people ask: native <details>, no script."""
    rows = "\n".join(
        f"<details>\n<summary>{t(f['q'])}</summary>\n<p>{t(f['a'])}</p>\n</details>" for f in fw["faq"]
    )
    return block("questions", FAQ_TITLE, rows, extra_class="faq")


def faq_jsonld(fw: dict) -> str:
    """The page's FAQPage block, the same questions and answers as faq_html."""
    data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in fw["faq"]
        ],
    }
    text = json.dumps(data, indent=1, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{text}\n</script>\n'


def see_also_html(fw: dict, tax: Taxonomy, paths: dict[str, str]) -> str:
    s = fw["see_also"]
    slug = s["framework"]
    open_ = tax.attrs("framework_open", framework=slug, problem=tax.framework_problem(slug),
                      location="framework_page")
    return (
        f'<p class="fw-see-also">{t(s["before"])}<a href="{a(paths[slug])}"{open_}>'
        f'{t(s["link_text"])}</a>{t(s["after"])}</p>'
    )


def framework_html(fw: dict, header: str, email: str, footer_line: str, tax: Taxonomy,
                   paths: dict[str, str]) -> str:
    url = SITE + fw["url_path"]
    title = f"{fw['name']} | Summerville Labs"
    meta = [
        ("When to use", t(fw["when_to_use"])),
        ("Who is in the room", t(fw["who"])),
        ("Format", t(fw["format"])),
    ]
    meta_html = "\n".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in meta)

    if fw.get("own_lenses"):
        # a. eyebrow, name, purpose, the legal lines; b. meta strip. No lens diagram: these
        # checks are not the six lenses.
        top = (
            '<div class="fw-head" id="top">\n<p class="eyebrow">Free framework</p>\n'
            f'<h1>{t(fw["name"])}</h1>\n<p class="lede">{t(fw["purpose"])}</p>\n'
            f'{legal_html(fw, tax)}<dl class="fw-meta">\n{meta_html}\n</dl>\n</div>'
        )
    else:
        if fw.get("legal_note"):
            raise SystemExit(f"{fw['slug']}: legal_note is only rendered with own_lenses")
        # a. eyebrow, name, purpose; b. meta strip
        top = (
            '<div class="fw-head fw-head-split" id="top">\n<div class="fw-head-text">\n<p class="eyebrow">Free framework</p>\n'
            f'<h1>{t(fw["name"])}</h1>\n<p class="lede">{t(fw["purpose"])}</p>\n'
            f'<dl class="fw-meta">\n{meta_html}\n</dl>\n</div>\n'
            f'{diagrams.d2_lenses(compact=True, used=tuple(lens["name"] for lens in fw["lenses"]))}\n</div>'
        )
    parts = [
        top,
        # c. how to use it
        block("how", "How to use it",
              '<ol class="fw-steps">\n' + "\n".join(f"<li>{t(s)}</li>" for s in fw["how_to_use"]) + "\n</ol>"),
    ]
    # d. tiers, phases or the framework's own table
    parts += structure_html(fw)
    # e. items by lens
    notes = f'<p class="fw-note">{t(CHECKBOX_NOTE)}</p>'
    if fw.get("items_note"):
        notes += f'\n<p class="fw-note">{t(fw["items_note"])}</p>'
    lenses = "\n".join(lens_html(fw, lens) for lens in fw["lenses"])
    parts.append(block("checks", fw.get("items_title", "The checks"), notes + "\n" + lenses))
    # f. decision rule or scoring
    dec = fw["decision"]
    inner = []
    if dec["rules"]:
        rules = labelled_list(dec["rules"])
        inner.append(split(rules, diagrams.d5_bands()) if fw.get("ladder") else rules)
    inner += [f"<p>{t(n)}</p>" for n in dec["notes"]]
    if fw.get("ladder"):
        lad = fw["ladder"]
        inner.append(f'<h3 id="ladder">{t(lad["title"])}</h3>')
        inner.append(split(labelled_list(lad["rungs"], tag="ol", cls="fw-ladder"), diagrams.d4_ladder()))
        inner.append(f"<p><strong>Rule:</strong> {t(lad['rule'])}</p>")
    parts.append(block("decision", dec["title"], "\n".join(inner)))
    # g. run it with Claude
    problem = tax.framework_problem(fw["slug"])
    get = tax.tally_url("download", fw["slug"], problem, fw["url_path"])
    parts.append(block(
        "claude", "Run it with Claude",
        f'<pre class="fw-prompt"><code>{t(fw["prompt"])}</code></pre>\n'
        f'<div class="fw-get">\n<p><a class="btn btn-primary" href="{a(get)}"{NEW_TAB}'
        f'{tax.attrs("download_request", framework=fw["slug"], problem=problem)}>'
        f"{t(GET_LABEL)}{NEW_TAB_NOTE} {ARROW_R}</a></p>\n"
        f'<p class="fw-note">{t(GET_NOTE)}</p>\n</div>',
    ))
    # g2. questions people ask, only when there are any
    if fw.get("faq"):
        parts.append(faq_html(fw))
    # h. where this comes from
    parts.append(block("source", "Where this comes from", f"<p>{t(fw['comes_from'])}</p>"))
    # i. further reading, only when there is any
    if fw["further_reading"]:
        links = "\n".join(
            f'<li><a href="{a(r["url"])}" rel="noopener"{tax.attrs("outbound_click", target="reference")}>'
            f'{t(r["label"])}</a></li>' for r in fw["further_reading"]
        )
        parts.append(block("reading", "Further reading",
                           f'<p class="fw-note">{t(FURTHER_READING_NOTE)}</p>\n<ul>\n{links}\n</ul>'))
    # i2. a pointer to a related framework, only when there is one
    if fw.get("see_also"):
        parts.append(see_also_html(fw, tax, paths))
    # j. call to action, then back to all frameworks
    mailto = f"mailto:{email}?subject={quote(fw['cta_subject'])}"
    book = tax.attrs("book_click", location="framework_page", problem=problem)
    parts.append(
        '<section class="fw-cta" aria-label="Book a call or send an email">\n'
        "<p>Want a second set of eyes?</p>\n"
        f'<div class="actions">\n<a class="btn btn-primary" href="{a(tax.calcom)}"{NEW_TAB}{book}>'
        f"Book 30 minutes{NEW_TAB_NOTE} {ARROW_R}</a>\n"
        f'<a class="btn" href="{a(mailto)}"{tax.attrs("email_click", location="framework_page")}>Email {ARROW_R}</a>\n'
        f'<a class="btn" href="/frameworks/"{tax.attrs("cta_click", location="framework_page", target="hub")}>'
        f"{ARROW_L} All frameworks</a>\n</div>\n</section>"
    )
    # k. license line, and the address for print
    parts.append(
        f'<p class="fw-license">{license_html(tax)}</p>\n<p class="fw-print-url">{t(url)}</p>'
    )
    content = "\n\n".join(parts)
    # The header's booking links come from index.html (location nav, no problem); on a framework
    # page they also carry the page's problem.
    nav_book = tax.attrs("book_click", location="nav")
    if header.count(nav_book) != 2:
        raise SystemExit("index.html header: expected two booking links")
    header = header.replace(nav_book, tax.attrs("book_click", location="nav", problem=problem))
    extra = faq_jsonld(fw) if fw.get("faq") else ""
    return head(title, fw["purpose"], url, tax, extra=extra) + page_shell(
        "fw-page", header, content, footer_line, script=tools_script(tax, fw["slug"]),
    )


TOOLS_SCRIPT = """/* Adds the Copy prompt and Print buttons under the prompt. Without this script they are
   not shown: the prompt stays on the page to select and copy, and the browser can print.
   Nothing is stored. */
(function () {
  var pre = document.querySelector(".fw-prompt");
  if (!pre || !window.getSelection || !document.createRange) { return; }
  var bar = document.createElement("p");
  bar.className = "fw-tools";
  var status = document.createElement("span");
  status.className = "fw-status";
  status.setAttribute("role", "status");
  function button(label, attrs) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "btn btn-small";
    b.textContent = label;
    for (var i = 0; i < attrs.length; i++) { b.setAttribute(attrs[i][0], attrs[i][1]); }
    bar.appendChild(b);
    return b;
  }
  function selectPrompt() {
    var range = document.createRange();
    range.selectNodeContents(pre);
    var sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }
  function said(ok) {
    status.textContent = ok ? "Prompt copied." : "Copy did not work here. The prompt is selected: press Ctrl+C or Cmd+C.";
  }
  button("Copy prompt", COPY).addEventListener("click", function () {
    var text = pre.textContent;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { said(true); }, function () { selectPrompt(); said(false); });
      return;
    }
    selectPrompt();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
    said(ok);
  });
  button("Print", PRINT).addEventListener("click", function () { window.print(); });
  bar.appendChild(status);
  pre.parentNode.insertBefore(bar, pre.nextSibling);
})();
"""


def tools_script(tax: Taxonomy, slug: str) -> str:
    copy = json.dumps([list(p) for p in tax.props("prompt_copy", framework=slug)])
    prnt = json.dumps([list(p) for p in tax.props("print", framework=slug)])
    return TOOLS_SCRIPT.replace("COPY)", copy + ")").replace("PRINT)", prnt + ")")


def hub_html(frameworks: list[dict], hub: dict, header: str, email: str, footer_line: str, tax: Taxonomy) -> str:
    url = f"{SITE}/frameworks/"
    how = "\n".join(f"<li><strong>{t(h['label'])}:</strong> {t(h['text'])}</li>" for h in hub["how"])
    pb = tax.attrs("framework_open", framework="ai-launch-playbook",
                   problem=tax.framework_problem("ai-launch-playbook"), location="hub")
    cards = [  # The AI Launch Playbook (tools/build_start.py) comes first, marked Start here.
        '<li class="card fw-card-start">\n'
        '<p class="card-badge"><span class="badge badge-teal">Start here</span></p>\n'
        f'<h3><a href="/start/"{pb}>The AI Launch Playbook&nbsp;{ARROW_R}</a></h3>\n'
        "<p>A free 90-day playbook for technical and non-technical leaders</p>\n"
        "</li>"
    ]
    for fw in frameworks:
        open_ = tax.attrs("framework_open", framework=fw["slug"],
                          problem=tax.framework_problem(fw["slug"]), location="hub")
        cards.append(
            '<li class="card">\n'
            f'<h3><a href="{a(fw["url_path"])}"{open_}>{t(fw["name"])}&nbsp;{ARROW_R}</a></h3>\n'
            f'<p>{t(fw["card_purpose"])}</p>\n'
            f'<ul class="tags"><li>Best for: {t(fw["best_for"])}</li></ul>\n'
            "</li>"
        )
    mailto = f"mailto:{email}?subject={quote(hub['cta_subject'])}"
    content = "\n\n".join([
        '<div class="fw-head" id="top">\n'
        f'<p class="eyebrow">{t(hub["eyebrow"])}</p>\n<h1>{t(hub["h1"])}</h1>\n'
        f'<p class="lede">{t(hub["line"])}</p>\n<p class="fw-hub-note">{t(hub["note"])}</p>\n</div>',
        block("how", hub["how_title"],
              f'{diagrams.d2_lenses()}\n<ol class="fw-steps">\n{how}\n</ol>'),
        block("list", hub["cards_title"], '<ul class="grid cols-3 fw-cards">\n' + "\n".join(cards) + "\n</ul>"),
        # Book 30 minutes first and email second, like every other page's help block
        '<section class="fw-cta" aria-label="Book a call or send an email">\n'
        f"<p>{t(hub['close_text'])}</p>\n"
        f'<div class="actions">\n<a class="btn btn-primary" href="{a(tax.calcom)}"{NEW_TAB}'
        f'{tax.attrs("book_click", location="hub")}>Book 30 minutes{NEW_TAB_NOTE} {ARROW_R}</a>\n'
        f'<a class="btn" href="{a(mailto)}"{tax.attrs("email_click", location="hub")}>Email {ARROW_R}</a>\n'
        "</div>\n</section>",
        f'<p class="fw-license">{license_html(tax)}</p>\n<p class="fw-print-url">{t(url)}</p>',
    ])
    return head(hub["title"], hub["meta_description"], url, tax) + page_shell(
        "fw-hub", header, content, footer_line
    )


def downloads_html(frameworks: list[dict], hub: dict, header: str, footer_line: str, tax: Taxonomy) -> str:
    """/downloads/: every framework's Markdown file. Not in the nav or the sitemap, and noindex."""
    url = f"{SITE}/downloads/"
    rows = []
    for fw in frameworks:
        # target="_blank" keeps the browser's download working: Umami's click handler
        # holds back a same-tab link until it has sent the event, which loses "download".
        rows.append(
            f'<li><a class="text-link" href="/{DOWNLOADS}/{fw["slug"]}.md" download target="_blank" rel="noopener"'
            f'{tax.attrs("download_file", framework=fw["slug"])}>{t(fw["name"])} (Markdown)</a>'
            f'<span class="fw-file-note">{t(fw["card_purpose"])}.</span></li>'
        )
    # The AI Launch Playbook: its PDF and its prompt pack (tools/build_start.py), first.
    pb = tax.attrs("download_file", framework="ai-launch-playbook")
    rows[:0] = [
        f'<li><a class="text-link" href="/{DOWNLOADS}/ai-launch-playbook.pdf" download target="_blank" rel="noopener"'
        f'{pb}>The AI Launch Playbook (PDF)</a><span class="fw-file-note">A free 90-day playbook for technical and '
        "non-technical leaders.</span></li>",
        f'<li><a class="text-link" href="/{DOWNLOADS}/ai-launch-prompts.md" download target="_blank" rel="noopener"'
        f'{pb}>The AI Launch Playbook: all 16 prompts (Markdown)</a><span class="fw-file-note">Every prompt with its '
        "phase and when to use it.</span></li>",
    ]
    d = hub["downloads"]
    content = "\n\n".join([
        '<div class="fw-head" id="top">\n'
        f'<p class="eyebrow">{t(hub["eyebrow"])}</p>\n<h1>{t(d["h1"])}</h1>\n'
        f'<p class="lede">{t(d["line"])}</p>\n</div>',
        block("files", d["files_title"], '<ul class="fw-files">\n' + "\n".join(rows) + "\n</ul>"),
        f'<p class="fw-back"><a class="btn" href="/frameworks/"{tax.attrs("cta_click", location="downloads", target="hub")}>'
        f"{ARROW_L} All frameworks</a></p>",
        f'<p class="fw-license">{license_html(tax)}</p>',
    ])
    return head(d["title"], d["meta_description"], url, tax, noindex=True) + page_shell(
        "fw-downloads", header, content, footer_line
    )


# ---------- Buyer pages ----------

def load_buyers(tax: Taxonomy) -> list[dict]:
    """src/buyers/<slug>.json, one per buyer in the taxonomy, in the taxonomy's order."""
    found = sorted(p.stem for p in BUYERS_SRC.glob("*.json"))
    if found != sorted(tax.buyers):
        raise SystemExit(f"src/buyers holds {found}, the taxonomy lists {sorted(tax.buyers)}")
    buyers = []
    for slug in tax.buyers:
        b = json.loads((BUYERS_SRC / f"{slug}.json").read_text(encoding="utf-8"))
        if b["slug"] != slug:
            raise SystemExit(f"src/buyers/{slug}.json holds slug {b['slug']!r}")
        if not 3 <= len(b["problems"]) <= 4:
            raise SystemExit(f"{slug}: three or four problems, not {len(b['problems'])}")
        if len(b["frameworks"]) < 2:
            raise SystemExit(f"{slug}: at least two frameworks")
        if b["problem"] not in tax.allowed["problem"]:
            raise SystemExit(f"{slug}: unknown problem {b['problem']!r}")
        buyers.append(b)
    return buyers


def service_formats(page: str, data: dict, tax: Taxonomy) -> dict[str, str]:
    """Each service's format and fee line, by slug, from src/services.json (tools/services.py). The buyer pages
    read them from here. The homepage card of each service must show its fee, name and format line as the
    source gives them."""
    sec = re.search(r'<section id="services".*?</section>', page, re.S)
    if not sec:
        raise SystemExit("index.html: no services section")
    seen = set()
    for art in re.findall(r'<article class="card.*?</article>', sec.group(0), re.S):
        name = html.unescape(re.search(r"<h3[^>]*>(.*?)</h3>", art, re.S).group(1))
        slug = tax.service_by_name.get(name, {}).get("slug")
        e = data["by_slug"].get(slug)
        fee = re.search(r'<p class="plan-fee">(.*?)</p>', art, re.S)
        unit = re.search(r'<p class="plan-unit">(.*?)</p>', art, re.S)
        if not e or not fee or not unit:
            raise SystemExit(f"index.html: service card {name!r} without a source entry, a fee or a format line")
        shown = re.sub(r"<[^>]+>", "", html.unescape(fee.group(1)))
        want = e["fee"]
        if shown != want or html.unescape(unit.group(1)) != e["unit"]:
            raise SystemExit(f"index.html: {name!r} shows {shown!r}, the source says {want!r}")
        seen.add(slug)
    if seen != set(data["by_slug"]):
        raise SystemExit(f"index.html: service cards {sorted(seen)} differ from src/services.json")
    return services.formats(data)


# The automation card starts with the launch gate checklist: its automation checks are the gate before a workflow
# runs on its own, and it is the Workflow Automation Sprint's own Start free link.
PROBLEM_FW_EXCEPTIONS = {("automation", "launch-gate-checklist")}


def check_problems(page: str, tax: Taxonomy, paths: dict[str, str]) -> None:
    """The homepage problems section: one card per taxonomy problem, none twice; every "How I help"
    link lands on a service card whose id is svc-<its taxonomy slug>; every "Start free" link opens a
    framework; the "other" card offers a conversation instead of a service."""
    sec = re.search(r'<section id="problems".*?</section>', page, re.S)
    if not sec:
        raise SystemExit("index.html: no problems section")
    services = re.search(r'<section id="services".*?</section>', page, re.S).group(0)
    ids = {}
    for art in re.findall(r'<article class="card[^"]*"[^>]*>.*?</article>', services, re.S):
        name = html.unescape(re.search(r"<h3[^>]*>(.*?)</h3>", art, re.S).group(1))
        m = re.match(r'<article class="card[^"]*" id="svc-([a-z0-9-]+)"', art)
        if not m or tax.service_by_name.get(name, {}).get("slug") != m.group(1):
            raise SystemExit(f"index.html: service card {name!r} needs id=\"svc-<its taxonomy slug>\"")
        ids[m.group(1)] = name
    cards = re.findall(r'<li class="card[^"]*" data-problem="([^"]+)">(.*?)</li>', sec.group(0), re.S)
    if "href=" in re.sub(r'<li class="card[^"]*" data-problem="[^"]+">.*?</li>', "", sec.group(0), flags=re.S):
        raise SystemExit("index.html problems: a link outside the problem cards")
    seen = [c[0] for c in cards]
    if sorted(seen) != sorted(tax.problems) or len(set(seen)) != len(seen):
        raise SystemExit(f"index.html problems: cards {seen} must be the taxonomy problems, once each")
    by_path = {v: k for k, v in paths.items()}
    for problem, body in cards:
        hrefs = re.findall(r'href="([^"]+)"', body)
        how = re.findall(r'href="#svc-([a-z0-9-]+)"', body)
        free = [h for h in hrefs if h in by_path]
        if problem == "other":
            if how or free or set(hrefs) != {tax.calcom}:
                raise SystemExit("index.html problems: the other card offers a conversation only")
            continue
        if len(how) != 1 or how[0] not in ids or not free:
            raise SystemExit(f"index.html problems: {problem!r} needs one service link and a framework")
        if f'>{t(ids[how[0]])}</a>' not in body:
            raise SystemExit(f"index.html problems: {problem!r} service link text differs from the card name")
        for h in free:  # a framework fits its card's problem; the one exception is written down here
            if tax.frameworks[by_path[h]] != problem and (problem, by_path[h]) not in PROBLEM_FW_EXCEPTIONS:
                raise SystemExit(f"index.html problems: {by_path[h]!r} does not fit the {problem!r} card")
        if set(hrefs) - {f"#svc-{how[0]}"} - set(free):
            raise SystemExit(f"index.html problems: {problem!r} has an unexpected link")


COST_ANSWER = ("The AI Operations Readiness and Risk Assessment starts at $4,500 and the Workflow Automation Sprint at "
               "$7,500, each a fixed fee. The Team AI Workshop starts at $2,000 per half day. Fractional and "
               "post-acquisition work are scoped on our call. You'll know the full cost before any work starts.")
# What a service price looks like. The site shows only the prices src/services.json gives (tools/services.py
# fee_line), each where the services are shown; the framework content may still name amounts (a law's penalties,
# a worked example), which are not prices of a service and do not match these.
FROM_PRICE = re.compile(r"[Ff]rom \$\s?[\d,]+[^<\n.]*")
OTHER_PRICE = re.compile(r"[Ss]tarting at \$|\$[\d,]+\s?/\s?mo(?:nth)?\b|[Ff]ounding[- ]client"
                         r"|minPrice|priceSpecification|\"price\"\s*:|plan-price|svc-tab-price")


def check_prices(outputs: dict[str, str], llms: str, data: dict) -> None:
    """Only the prices src/services.json shows: the FAQ answers "What does it cost?" with COST_ANSWER, which names
    each shown price's amount and no other; the JSON-LD makes no offers; every "From $..." in llms.txt and every
    output is one of the shown fee lines; no monthly or founding-client price or price markup anywhere."""
    shown = {e["fee"] for e in data["by_slug"].values() if e["fee"].startswith("From $")}
    page = outputs["index.html"]
    if f"<summary>What does it cost?</summary>\n<p>{t(COST_ANSWER)}</p>\n</details>" not in page:
        raise SystemExit("index.html FAQ: What does it cost? must be answered with COST_ANSWER")
    money = re.compile(r"\$\d{1,3}(?:,\d{3})*")
    amounts = set(money.findall(COST_ANSWER))
    if amounts != {money.search(p).group(0) for p in shown}:
        raise SystemExit(f"COST_ANSWER names {sorted(amounts)}; the services show {sorted(shown)}")
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        if '"makesOffer"' in raw or '"offers"' in raw:
            raise SystemExit("index.html JSON-LD: no offers")
    for rel, text in [("llms.txt", llms), *outputs.items()]:
        if not rel.endswith((".html", ".md", ".txt")):
            continue
        m = OTHER_PRICE.search(text)
        if m:
            raise SystemExit(f"{rel}: a price the site does not show, or price markup ({m.group(0)!r})")
        for m in FROM_PRICE.finditer(text):
            if not any(m.group(0).lower().startswith(p.lower()) for p in shown):
                raise SystemExit(f"{rel}: {m.group(0)!r} is not one of the shown prices {sorted(shown)}")
    for e in data["by_slug"].values():
        if e["fee"] not in llms:
            raise SystemExit(f"llms.txt: {e['name']!r} should say {e['fee']!r}")


ABOUT_FILE = "about/index.html"
ABOUT_TITLE = "About | Summerville Labs"
ABOUT_DESCRIPTION = ("Evan Summerville founded Summerville Labs after 12+ years leading delivery, IT, and M&A technical "
                     "integration. The mission, the method, how he builds, selected builds, his track record, "
                     "certifications and education.")


def about_html(header: str, footer_line: str, tax: Taxonomy, paths: dict[str, str]) -> str:
    """The About page: src/about.html.in (hand-written sections) inside the site header and footer, with
    diagram D1 written between its markers and the content's links tagged with location about."""
    src = (ROOT / "src/about.html.in").read_text(encoding="utf-8")
    src = re.sub(r"\A<!--.*?-->\s*", "", src, flags=re.S)
    content = tag_page(diagrams.fill_about(src), tax, paths, "about")
    # This page's own nav links say so to assistive technology
    here = '<a href="/about/" '
    if header.count(here) != 2:
        raise SystemExit("about page: the header should have two About links")
    header = header.replace(here, '<a href="/about/" aria-current="page" ')
    return head(ABOUT_TITLE, ABOUT_DESCRIPTION, SITE + "/about/", tax) + f"""<body class="landing about">
<a class="skip" href="#main">Skip to content</a>

{header}

<main id="main">

{content}
</main>

<footer>
<div class="wrap">
{footer_line}
</div>
</footer>
</body>
</html>
"""


PROBLEM_LINE = ("Not ready for a call?", "Tell me what's slowing your team down.")


def problem_line(tax: Taxonomy, path: str, location: str, problem: str = "", buyer: str = "") -> str:
    """The low-commitment path under a booking button: the Tally form, with intent=problem and the page's path."""
    props = {"location": location, **({"problem": problem} if problem else {}), **({"buyer": buyer} if buyer else {})}
    return (f'<p class="contact-alt">{t(PROBLEM_LINE[0])} <a class="text-link" href="{a(tax.problem_form_url(path))}"'
            f'{NEW_TAB}{tax.attrs("problem_form", **props)}>{t(PROBLEM_LINE[1])}{NEW_TAB_NOTE}</a></p>')


WORK_FILE = "work/index.html"
WORK_TITLE = "Selected Work | Summerville Labs"
WORK_DESCRIPTION = ("Selected work: 12+ years leading technical programs and IT, launch readiness and go/no-go gates at "
                    "Alkami Technology and Twilio, and programs under PCI, SOC, SOX, and ITAR controls.")
# The proof, as Evan wrote it (typos fixed only). No testimonials, no outcome figures. The homepage proof block
# shows the first four lines and links here; check_work keeps the two in step.
WORK_LINES = (
    "12+ years leading technical programs and IT across satellite imaging, identity verification, online auctions, "
    "digital banking, and cloud communications.",
    "Most recently Senior Manager, Technical Program Management at Twilio, leading a team of TPMs.",
    "Ran launch readiness and go/no-go gates for product releases at Alkami Technology and Twilio.",
    "Delivered programs under PCI, SOC, SOX, and ITAR controls; M&A technical integration experience.",
    "Earlier roles at Google, Jumio, Copart, and Skybox Imaging.",
    "PMP, PMI-ACP, PSM I, ITIL v3 Foundations, AWS Cloud Practitioner.",
    "Builds with Claude, Claude Code, n8n, and Docker. Self-built systems: a job search pipeline, publishing agents, "
    "and a trading research system, run as open-ended research.",
)
HOME_PROOF = 4


def work_html(header: str, footer_line: str, tax: Taxonomy) -> str:
    """/work/: Selected work, in the nav and linked from the homepage proof block."""
    path = "/work/"
    here = '<a href="/work/" '
    if header.count(here) != 2:
        raise SystemExit("work page: the header should have two Selected work links")
    header = header.replace(here, '<a href="/work/" aria-current="page" ')
    lines = "\n".join(f"<li>{t(x)}</li>" for x in WORK_LINES)
    book = tax.attrs("book_click", location="work")
    content = "\n\n".join([
        '<div class="fw-head" id="top">\n<p class="eyebrow">Proof</p>\n<h1>Selected work</h1>\n'
        '<p class="lede">The experience behind Summerville Labs.</p>\n</div>',
        f'<section class="fw-block" id="record" aria-label="Selected work">\n<ul class="proof-list">\n{lines}\n</ul>\n'
        f'<p>More on how I work on the <a href="/about/"{tax.attrs("cta_click", location="work", target="about")}>'
        "About page</a>.</p>\n</section>",
        '<section class="fw-cta" aria-label="Book a call">\n<p>Have a problem like these slowing your team down?</p>\n'
        f'<div class="actions">\n<a class="btn btn-primary" href="{a(tax.calcom)}"{NEW_TAB}{book}>'
        f"Book 30 minutes{NEW_TAB_NOTE} {ARROW_R}</a>\n</div>\n"
        f"{problem_line(tax, path, 'work')}\n</section>",
    ])
    return head(WORK_TITLE, WORK_DESCRIPTION, SITE + path, tax) + page_shell("fw-work", header, content, footer_line)


def check_work(page: str) -> None:
    """The homepage proof block shows the first HOME_PROOF lines of WORK_LINES, word for word, and links to /work/."""
    sec = re.search(r'<section id="proof".*?</section>', page, re.S)
    if not sec:
        raise SystemExit("index.html: no proof section")
    shown = [html.unescape(x) for x in re.findall(r"<li>(.*?)</li>", sec.group(0))]
    if shown != list(WORK_LINES[:HOME_PROOF]) or 'href="/work/"' not in sec.group(0):
        raise SystemExit("index.html proof: the first lines of WORK_LINES and a link to /work/")


ASSISTANT_FILE = "assistant/index.html"
ASSISTANT_TITLE = "Summerville Labs Assistant | Summerville Labs"
ASSISTANT_DESCRIPTION = "Summerville Labs Assistant, an internal operations tool. Not offered to the public."
# The note moved here from the homepage FAQ, word for word. It is the home page of the Google OAuth app.
ASSISTANT_NOTE = (
    "<p>Internal tools: Summerville Labs Assistant, an internal operations tool. Not offered to the public.</p>\n"
    "<p>With an authorized user's permission, Summerville Labs Assistant reads that user's Gmail, Google Calendar, "
    'and Google Tasks to help with internal scheduling, task planning, and email triage. See the <a href="/privacy">'
    "privacy policy</a> for how it handles Google data.</p>"
)


def assistant_html(header: str, footer_line: str, tax: Taxonomy) -> str:
    """/assistant/: the internal tool's note, noindex and not in the sitemap; the footer and the privacy
    policy link to it."""
    url = SITE + "/assistant/"
    content = (
        '<div class="fw-head" id="top">\n<p class="eyebrow">Internal tools</p>\n'
        "<h1>Summerville Labs Assistant</h1>\n</div>\n\n"
        f'<section class="fw-block assistant-note" aria-label="About the assistant">\n{ASSISTANT_NOTE}\n</section>'
    )
    return head(ASSISTANT_TITLE, ASSISTANT_DESCRIPTION, url, tax, noindex=True) + page_shell(
        "fw-assistant", header, content, footer_line
    )


# The launch gate checklist moved to /frameworks/launch-gate-checklist/. GitHub Pages sends no server
# redirects, so the old addresses (/launch-gate-checklist and /launch-gate-checklist.html, one file) are a
# page that sends the reader on at once: a script that keeps any #anchor, and a meta refresh without it.
def moved_html(old_file: str, new_path: str, name: str) -> str:
    url = SITE + new_path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{t(name)} has moved | Summerville Labs</title>
<link rel="canonical" href="{a(url)}">
<meta http-equiv="refresh" content="0; url={a(new_path)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css">
<script>location.replace({json.dumps(new_path)} + location.hash);</script>
</head>
<body>
<main id="main">
<h1>{t(name)} has moved</h1>
<p>It is now at <a href="{a(new_path)}">{t(url.replace("https://", ""))}</a>.</p>
</main>
</body>
</html>
"""


MOVED = {"launch-gate-checklist.html": "launch-gate-checklist"}
# Buyer pages that were narrowed away (the site names one primary audience and the partner page): each old
# address sends the reader to the homepage.
GONE = {"for/accounting-firms/index.html": "/", "for/acquirers/index.html": "/"}


def buyer_html(b: dict, frameworks: list[dict], formats: dict[str, str],
               header: str, footer_line: str, tax: Taxonomy) -> str:
    path = tax.buyer_path(b["slug"])
    url = SITE + path
    by_slug = {fw["slug"]: fw for fw in frameworks}
    problems = "\n".join(f"<li>{t(p)}</li>" for p in b["problems"])
    offers = []
    for o in b["offers"]:
        if o["service"] not in formats:
            raise SystemExit(f"{b['slug']}: offer {o['service']!r} is not a homepage service")
        name = tax.services[o["service"]]["name"]
        offers.append(f"<li><strong>{t(name)}:</strong> {t(formats[o['service']])}. {t(o['text'])}</li>")
    offers_note = f'\n<p>{t(b["offers_note"])}</p>' if b.get("offers_note") else ""
    free = []
    for slug in b["frameworks"]:
        if slug not in by_slug:
            raise SystemExit(f"{b['slug']}: unknown framework {slug!r}")
        fw = by_slug[slug]
        open_ = tax.attrs("framework_open", framework=slug, problem=tax.framework_problem(slug),
                          location="buyer_page", buyer=b["slug"])
        free.append(f'<li><a class="text-link" href="{a(fw["url_path"])}"{open_}>{t(fw["name"])}</a>'
                    f'<span class="fw-file-note">{t(fw["card_purpose"])}.</span></li>')
    book = tax.attrs("book_click", location="buyer_page", problem=b["problem"], buyer=b["slug"])
    content = "\n\n".join([
        '<div class="fw-head" id="top">\n'
        f'<p class="eyebrow">{t(BUYER_EYEBROW)}</p>\n<h1>{t(b["h1"])}</h1>\n'
        f'<p class="lede">{t(b["lede"])}</p>\n</div>',
        block("start", BUYER_PROBLEMS_TITLE, f'<ul class="fw-steps">\n{problems}\n</ul>'),
        block("offers", BUYER_OFFERS_TITLE, '<ul class="fw-rules">\n' + "\n".join(offers) + f"\n</ul>{offers_note}"),
        block("free", BUYER_FREE_TITLE, '<ul class="fw-files">\n' + "\n".join(free) + "\n</ul>"),
        '<section class="fw-cta" aria-label="Book a call">\n'
        f"<p>{t(b['cta_text'])}</p>\n"
        f'<div class="actions">\n<a class="btn btn-primary" href="{a(tax.calcom)}"{NEW_TAB}{book}>'
        f"Book 30 minutes{NEW_TAB_NOTE} {ARROW_R}</a>\n</div>\n"
        f"{problem_line(tax, path, 'buyer_page', b['problem'], b['slug'])}\n</section>",
    ])
    # The header's booking links also carry the page's problem and buyer, like a framework page's.
    nav_book = tax.attrs("book_click", location="nav")
    if header.count(nav_book) != 2:
        raise SystemExit("index.html header: expected two booking links")
    header = header.replace(nav_book, tax.attrs("book_click", location="nav", problem=b["problem"], buyer=b["slug"]))
    # the tab title is the heading, or a shorter "title" where the heading would pass about 65 characters
    title = f"{b.get('title', b['h1'])} | Summerville Labs"
    if len(title) > 65:
        raise SystemExit(f"{b['slug']}: page title {title!r} is over 65 characters; give the buyer a short title")
    return head(title, b["description"], url, tax) + page_shell("fw-buyer", header, content, footer_line)


# ---------- Markdown ----------

def cell(text: str) -> str:
    return text.replace("|", "\\|")


def framework_md(fw: dict, paths: dict[str, str]) -> str:
    url = SITE + fw["url_path"]
    out = [f"# {fw['name']}", "", fw["purpose"], ""]
    if fw.get("legal_note"):
        src = fw["law_source"]
        out += [f"**{fw['legal_note']}**", ""]
        out.append(f"- Source: [{src['label']}]({src['url']})")
        out.append(f"- Last reviewed: {reviewed(fw)}")
        out.append(f"- Web page: {url}")
    else:
        out.append(f"- Source: {url}")
    out.append(f"- License: {LICENSE_TEXT} License deed: {LICENSE_URL}")
    out += [
        f"- When to use: {fw['when_to_use']}",
        f"- Who is in the room: {fw['who']}",
        f"- Format: {fw['format']}",
        "",
        "## How to use this with Claude or another AI assistant",
        "",
        "Attach this file, then send the prompt below with the brackets filled in.",
        "",
        f"> {fw['prompt']}",
        "",
        "## How to use it",
        "",
    ]
    out += [f"{n}. {s}" for n, s in enumerate(fw["how_to_use"], 1)]
    out.append("")
    for s in fw.get("structure", []):
        out += [f"## {s['title']}", ""]
        if s["type"] in ("tiers", "phases"):
            out += [f"- **{e['label']}**" + (f": {e['text']}" if e["text"] else "") for e in s["entries"]]
        elif s["type"] == "table":
            out.append("| " + " | ".join(s["columns"]) + " |")
            out.append("|" + "---|" * len(s["columns"]))
            out += ["| " + " | ".join(cell(v) for v in r) + " |" for r in s["rows"]]
        elif s["type"] == "worksheet":
            out += ["| # | Line | Your answer |", "|---|---|---|"]
            for n, line in enumerate(s["lines"], 1):
                text = f" {line['text']}" if line["text"] else ""
                label = line["label"] + (":" if line["text"] else "")
                out.append(f"| {n} | **{cell(label)}**{cell(text)} | |")
        elif s["type"] == "formula":
            out += [f"> {s['formula']}", "", f"**{s['example_label']}:** {s['example']}"]
        out.append("")
    out += [f"## {fw.get('items_title', 'The checks')}", ""]
    if fw.get("items_note"):
        out += [fw["items_note"], ""]
    for lens in fw["lenses"]:
        out += [f"### {lens['name']}", ""]
        if lens.get("note"):
            out += [lens["note"], ""]
        col = item_columns(fw)
        stage = fw["stage_label"] if fw.get("own_lenses") else "Tier or Phase"
        out.append(f"| ID | {col['check']} | {col['evidence']} | {col['owner']} | {col['gate']} | {stage}"
                   " | Status | Evidence link |")
        out.append("|---|---|---|---|---|---|---|---|")
        for it in lens["items"]:
            cells = [it["id"], it["check"], it["evidence"], it["owner"], it["gate"], it["stage"]]
            out.append("| " + " | ".join(cell(c) for c in cells) + " | | |")
        out.append("")
    dec = fw["decision"]
    out += [f"## {dec['title']}", ""]
    if dec["rules"]:
        out += [f"- **{r['label']}:** {r['text']}" for r in dec["rules"]]
        out.append("")
    for n in dec["notes"]:
        out += [n, ""]
    if fw.get("ladder"):
        lad = fw["ladder"]
        out += [f"### {lad['title']}", ""]
        out += [f"{n}. **{r['label']}:** {r['text']}" for n, r in enumerate(lad["rungs"], 1)]
        out += ["", f"**Rule:** {lad['rule']}", ""]
    if fw.get("faq"):
        out += [f"## {FAQ_TITLE}", ""]
        for f in fw["faq"]:
            out += [f"### {f['q']}", "", f["a"], ""]
    out += ["## Where this comes from", "", fw["comes_from"], ""]
    if fw["further_reading"]:
        out += ["## Further reading", "", FURTHER_READING_NOTE, ""]
        out += [f"- [{r['label']}]({r['url']})" for r in fw["further_reading"]]
        out.append("")
    if fw.get("see_also"):
        s = fw["see_also"]
        target = SITE + paths[s["framework"]]
        out += [f"{s['before']}[{s['link_text']}]({target}){s['after']}", ""]
    return "\n".join(out)


# ---------- Build and check ----------

def build() -> dict[str, str]:
    frameworks, hub = load()
    tax = Taxonomy()
    outputs: dict[str, str] = {}
    paths = {fw["slug"]: fw["url_path"] for fw in frameworks}
    plans = services.load(tax)
    home = diagrams.fill_home((ROOT / "index.html").read_text(encoding="utf-8"))
    home = services.fill_home(home, plans, tax, paths)
    outputs["index.html"], _ = tag_home(home, tax, paths)
    outputs["404.html"] = with_umami((ROOT / "404.html").read_text(encoding="utf-8"), tax)
    header, email, footer_line = homepage_parts(outputs["index.html"])
    for fw in frameworks:
        page = framework_html(fw, header, email, footer_line, tax, paths)
        for rel in fw["page_files"]:
            outputs[rel] = page
        outputs[f"{DOWNLOADS}/{fw['slug']}.md"] = framework_md(fw, paths)
    outputs[HUB_FILE] = hub_html(frameworks, hub, header, email, footer_line, tax)
    outputs[DOWNLOADS_FILE] = downloads_html(frameworks, hub, header, footer_line, tax)
    formats = service_formats(outputs["index.html"], plans, tax)
    check_problems(outputs["index.html"], tax, paths)
    for b in load_buyers(tax):
        rel = tax.buyer_path(b["slug"]).strip("/") + "/index.html"
        outputs[rel] = buyer_html(b, frameworks, formats, header, footer_line, tax)
    for old, new in GONE.items():
        if old in outputs:
            raise SystemExit(f"{old}: a buyer page again; remove it from GONE")
        outputs[old] = moved_html(old, new, "This page")
    outputs[ABOUT_FILE] = about_html(header, footer_line, tax, paths)
    outputs[ASSISTANT_FILE] = assistant_html(header, footer_line, tax)
    check_work(outputs["index.html"])
    outputs[WORK_FILE] = work_html(header, footer_line, tax)
    by_slug = {fw["slug"]: fw for fw in frameworks}
    for old, slug in MOVED.items():
        if old in outputs:
            raise SystemExit(f"{old}: still a page of its own; it should only send readers on")
        outputs[old] = moved_html(old, by_slug[slug]["url_path"], by_slug[slug]["name"][:1].upper() + by_slug[slug]["name"][1:])
    outputs.update(art.outputs())
    import build_start
    outputs.update(build_start.build(header, footer_line, tax, paths, plans))
    check_prices(outputs, (ROOT / "llms.txt").read_text(encoding="utf-8"), plans)
    if set(tax.frameworks) - tax.playbooks != {fw["slug"] for fw in frameworks}:
        raise SystemExit("src/analytics/taxonomy.json frameworks differ from src/frameworks")
    for rel in list(outputs):
        if rel.endswith(".html"):
            outputs[rel] = with_page(outputs[rel], page_path(rel), tax)
    check_sitemap(outputs)
    for rel, text in outputs.items():
        if chr(0x2014) in text or chr(0x2013) in text:
            raise SystemExit(f"{rel}: contains an em or en dash")
        if rel.endswith(".html"):
            check_jsonld(rel, text)
    return outputs


def check_sitemap(outputs: dict[str, str]) -> None:
    """sitemap.xml lists every page a search engine may index (no noindex), once, and nothing else; the
    privacy policy is listed as /privacy. robots.txt exists and points to the sitemap."""
    xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    listed = re.findall(r"<loc>https://summervillelabs\.com([^<]*)</loc>", xml)
    pages = {page_path(rel) for rel, text in outputs.items()
             if rel.endswith(".html") and rel != "404.html" and '<meta name="robots" content="noindex">' not in text}
    pages.add("/privacy")
    if sorted(listed) != sorted(pages) or len(set(listed)) != len(listed):
        raise SystemExit(f"sitemap.xml: missing {sorted(pages - set(listed))}, extra {sorted(set(listed) - pages)}")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if "Sitemap: https://summervillelabs.com/sitemap.xml" not in robots:
        raise SystemExit("robots.txt: no Sitemap line")


def write(outputs: dict[str, str], root: Path) -> None:
    for rel, text in outputs.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


# Binary outputs rendered by tools/build_start.py --pdf; its --check compares them.
RENDERED = {"downloads/ai-launch-playbook.pdf"}


def check(outputs: dict[str, str]) -> int:
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        write(outputs, Path(tmp))
        for rel in sorted(outputs):
            committed = ROOT / rel
            if not committed.exists():
                problems.append(f"missing: {rel}")
            elif not filecmp.cmp(committed, Path(tmp) / rel, shallow=False):
                problems.append(f"differs: {rel}")
    stray = sorted(
        str(p.relative_to(ROOT))
        for p in list((ROOT / DOWNLOADS).glob("*")) + list((ROOT / "frameworks").glob("*"))
        + list((ROOT / "for").glob("**/*")) + list((ROOT / art.ART_DIR).glob("*"))
        + list((ROOT / "about").glob("**/*")) + list((ROOT / "start").glob("**/*"))
        if p.is_file()
        if str(p.relative_to(ROOT)) not in outputs and str(p.relative_to(ROOT)) not in RENDERED
    )
    problems += [f"not generated: {s}" for s in stray]
    for p in problems:
        print(p)
    print(f"{len(outputs)} outputs checked: " + ("FAIL" if problems else "OK, no drift"))
    return 1 if problems else 0


def tracking_plan() -> list[dict]:
    """The homepage links: the event each carries, or why it carries none."""
    frameworks, _ = load()
    paths = {fw["slug"]: fw["url_path"] for fw in frameworks}
    tax = Taxonomy()
    home = diagrams.fill_home((ROOT / "index.html").read_text(encoding="utf-8"))
    home = services.fill_home(home, services.load(tax), tax, paths)
    return tag_home(home, tax, paths)[1]


def main(argv: list[str]) -> int:
    if "--plan" in argv:
        print(json.dumps(tracking_plan(), indent=1))
        return 0
    outputs = build()
    if "--check" in argv:
        return check(outputs)
    write(outputs, ROOT)
    for rel in sorted(outputs):
        print("wrote", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
