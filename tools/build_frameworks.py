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
from tracking import NEW_TAB, NEW_TAB_NOTE, Taxonomy, tag_home, tag_page, with_umami  # noqa: E402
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
    "Free. One short form unlocks all seven downloads: Markdown with evidence and status columns, "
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
        '<section class="fw-cta" aria-label="Start a conversation">\n'
        f"<p>{t(hub['close_text'])}</p>\n"
        f'<div class="actions">\n<a class="btn btn-primary" href="{a(mailto)}"{tax.attrs("email_click", location="hub")}>'
        f"{t(hub['close_link'].rstrip('.'))} {ARROW_R}</a>\n</div>\n</section>",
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
    """Each service's format and price, by slug, from src/services.json (tools/services.py). The buyer pages
    read prices from here; the FAQ "What does it cost?" list, the JSON-LD makesOffer and llms.txt repeat them
    by hand, and check_prices refuses a build where any of those differs. The homepage card of each service
    must show its price, name and unit line as the source gives them."""
    sec = re.search(r'<section id="services".*?</section>', page, re.S)
    if not sec:
        raise SystemExit("index.html: no services section")
    seen = set()
    for art in re.findall(r'<article class="card.*?</article>', sec.group(0), re.S):
        name = html.unescape(re.search(r"<h3[^>]*>(.*?)</h3>", art, re.S).group(1))
        slug = tax.service_by_name.get(name, {}).get("slug")
        e = data["by_slug"].get(slug)
        price = re.search(r'<p class="plan-price">(.*?)</p>', art, re.S)
        unit = re.search(r'<p class="plan-unit">(.*?)</p>', art, re.S)
        if not e or not price or not unit:
            raise SystemExit(f"index.html: service card {name!r} without a source entry, a price or a unit line")
        shown = re.sub(r"<[^>]+>", "", html.unescape(price.group(1)))
        want = e["price"] + (f" {e['price_suffix']}" if e.get("price_suffix") else "")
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


def check_prices(page: str, llms: str, formats: dict[str, str], tax: Taxonomy) -> None:
    """Every hand-written copy of a starting-at price matches the service's format pill."""
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    graph = json.loads(ld.group(1))["@graph"] if ld else []
    offers = next((n.get("makesOffer", []) for n in graph if n.get("@type") == "ProfessionalService"), [])
    by_name = {o["itemOffered"]["name"]: o for o in offers}
    if set(by_name) != {tax.services[s]["name"] for s in formats}:
        raise SystemExit(f"index.html JSON-LD makesOffer names {sorted(by_name)} differ from the service cards")
    for slug, pill in formats.items():
        name = tax.services[slug]["name"]
        m = re.search(r"from \$([\d,]+)", pill)
        if not m:
            raise SystemExit(f"index.html: no starting-at price in the {name!r} pill")
        amount = m.group(1)
        if by_name[name]["priceSpecification"]["minPrice"] != int(amount.replace(",", "")):
            raise SystemExit(f"index.html JSON-LD: {name!r} minPrice differs from its pill")
        if f"<li>{t(name)}: from ${amount}" not in page:
            raise SystemExit(f"index.html FAQ: {name!r} price differs from its pill")
        line = next((x for x in llms.splitlines() if x.startswith(f"- {name}:")), "")
        if not re.search(rf"[Ff]rom \${re.escape(amount)}\b", line):
            raise SystemExit(f"llms.txt: {name!r} price differs from its pill")


ABOUT_FILE = "about/index.html"
ABOUT_TITLE = "About | Summerville Labs"
ABOUT_DESCRIPTION = ("Evan Summerville founded Summerville Labs after 12+ years leading delivery, IT, and M&A technical "
                     "integration. The mission, the method, how he builds, selected builds, his track record and credentials.")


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
        f"Book 30 minutes{NEW_TAB_NOTE} {ARROW_R}</a>\n</div>\n</section>",
    ])
    # The header's booking links also carry the page's problem and buyer, like a framework page's.
    nav_book = tax.attrs("book_click", location="nav")
    if header.count(nav_book) != 2:
        raise SystemExit("index.html header: expected two booking links")
    header = header.replace(nav_book, tax.attrs("book_click", location="nav", problem=b["problem"], buyer=b["slug"]))
    title = f"{b['h1']} | Summerville Labs"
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
    check_prices(outputs["index.html"], (ROOT / "llms.txt").read_text(encoding="utf-8"), formats, tax)
    check_problems(outputs["index.html"], tax, paths)
    for b in load_buyers(tax):
        rel = tax.buyer_path(b["slug"]).strip("/") + "/index.html"
        outputs[rel] = buyer_html(b, frameworks, formats, header, footer_line, tax)
    outputs[ABOUT_FILE] = about_html(header, footer_line, tax, paths)
    outputs.update(art.outputs())
    import build_start
    outputs.update(build_start.build(header, footer_line, tax, paths, plans))
    if set(tax.frameworks) - tax.playbooks != {fw["slug"] for fw in frameworks}:
        raise SystemExit("src/analytics/taxonomy.json frameworks differ from src/frameworks")
    for rel, text in outputs.items():
        if chr(0x2014) in text or chr(0x2013) in text:
            raise SystemExit(f"{rel}: contains an em or en dash")
        if rel.endswith(".html"):
            check_jsonld(rel, text)
    return outputs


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
