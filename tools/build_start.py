#!/usr/bin/env python3
"""Build "Start here": The AI Launch Playbook at /start/.

The single source of truth is src/start/playbook.json and src/start/prompts.json, with the
plans from src/services.json (tools/services.py). The pages share the framework pages'
templates (tools/build_frameworks.py: head, shell, header and footer). Outputs:

    start/index.html                  the overview
    start/<phase>/index.html          the five phases
    start/build/index.html            Build your first version (Phase 3's first step)
    start/prompts/index.html          every prompt (the count comes from prompts.json)
    start/toolkit/index.html          scorecards, templates, glossary, rules
    start/print/index.html            the whole playbook on one page (noindex; the PDF's source)
    downloads/ai-launch-prompts.md    the prompt pack
    downloads/ai-launch-playbook.pdf  the PDF, rendered from start/print/ with --pdf

build_frameworks.py builds the HTML and Markdown with every other page, so its --check
covers them. This script adds the PDF:

    python3 tools/build_start.py --check   HTML and Markdown drift, then the PDF (page count
                                           and pdftotext output against a fresh render)
    python3 tools/build_start.py --pdf     render the PDF into downloads/

Rendering needs Playwright with Chromium (run with the Python that has it, and set
PLAYWRIGHT_BROWSERS_PATH if its browsers are not in the default place) and pdftotext.
Everything else is the Python 3 standard library.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_frameworks as bf  # noqa: E402
import services  # noqa: E402
import start_diagrams  # noqa: E402
from tracking import NEW_TAB, NEW_TAB_NOTE, Taxonomy  # noqa: E402

ROOT = bf.ROOT
SRC = ROOT / "src" / "start"
BOOK_TITLE = json.loads((SRC / "playbook.json").read_text(encoding="utf-8"))["name"]  # the PDF's title
SITE = bf.SITE
SLUG = "ai-launch-playbook"
PROBLEM = "ai-readiness"
PDF_FILE = "downloads/ai-launch-playbook.pdf"
PACK_FILE = "downloads/ai-launch-prompts.md"
PRINT_FILE = "start/print/index.html"
ARROW_R, ARROW_L = bf.ARROW_R, bf.ARROW_L
t, a = bf.t, bf.a
LOCATIONS = {"overview": "start", "phase": "phase_page", "build": "build_page", "prompts": "start_prompts",
             "toolkit": "start_toolkit"}
DIY_TITLE = "Where do-it-yourself stops"
DIY_MAX = 4  # the Build page: one box for each of its four paths


def copy_links(node) -> list[dict]:
    """Every {"text", "link", "href"} line in the playbook's copy that points inside the playbook."""
    if isinstance(node, list):
        return [x for n in node for x in copy_links(n)]
    if not isinstance(node, dict):
        return []
    if "link" in node and str(node.get("href", "")).startswith("/start/"):
        return [node]
    return [x for n in node.values() for x in copy_links(n)]


def load() -> tuple[dict, list[dict]]:
    book = json.loads((SRC / "playbook.json").read_text(encoding="utf-8"))
    prompts = json.loads((SRC / "prompts.json").read_text(encoding="utf-8"))["prompts"]
    ids = [p["id"] for p in prompts]
    if not prompts or ids != [f"p{i:02d}" for i in range(1, len(prompts) + 1)]:
        raise SystemExit(f"src/start/prompts.json: p01 onward, in order, none missing; found {ids}")
    if [p["number"] for p in prompts] != list(range(1, len(prompts) + 1)):
        raise SystemExit("src/start/prompts.json: each prompt's number must match its id")
    slugs = [ph["slug"] for ph in book["phases"]]
    if slugs != ["get-ready", "pick-the-problem", "make-it-safe", "prove-it-small", "launch-and-decide"]:
        raise SystemExit(f"src/start/playbook.json: five phases in order, found {slugs}")
    build = book["build"]
    if build["slug"] != "build":
        raise SystemExit("src/start/playbook.json: the Build page's slug is build")
    steps = [*book["phases"], build]  # every page with its own prompts: the five phases and Build
    for p in prompts:
        if not set(p["phases"]) <= {s["slug"] for s in steps}:
            raise SystemExit(f"{p['id']}: unknown phase")
    for ph in steps:
        for pid in ph["prompts"]:
            if ph["slug"] not in prompts[int(pid[1:]) - 1]["phases"]:
                raise SystemExit(f"{ph['slug']}: lists {pid}, whose phases do not include it")
        if not ph["small_team"].startswith("Small team: "):
            raise SystemExit(f"{ph['slug']}: the small-team line must start with 'Small team: '")
        if not ph.get("example"):
            raise SystemExit(f"{ph['slug']}: no worked example")
    scores = [(r[0], int(r[1].removeprefix("Example: "))) for x in book["phases"][0]["example"] if "table" in x for r in x["table"]["rows"]]
    if scores != start_diagrams.G4_BARS:  # one set of example scores: the chart beside Phase 0 and the worked example
        raise SystemExit(f"the readiness chart (G4_BARS) and the worked example's scores differ: {start_diagrams.G4_BARS} and {scores}")
    # A part of the playbook is called by the name printed on it: the PDF has no "Build page" to click.
    names = {"/start/build/": build["title"], "/start/make-it-safe/#four-ways": start_diagrams.G7_TITLE,
             "/start/toolkit/#readiness": book["toolkit"]["readiness"]["title"]}
    for item in copy_links(book):
        name = names.get(item["href"], "")
        if not item["link"].startswith(name):
            raise SystemExit(f"src/start/playbook.json: a link to {item['href']} must use its printed name, {name!r}: {item['link']!r}")
    toolkit = {p["id"] for p in prompts if p["phase_label"] == "Toolkit"}
    shown = {pid for ph in steps for pid in ph["prompts"]} | toolkit
    if shown != set(ids):
        raise SystemExit(f"prompts never shown on a phase page, Build, or the toolkit: {sorted(set(ids) - shown)}")
    letters = [p["letter"] for p in build["paths"]]
    if letters != ["a", "b", "c", "d"]:
        raise SystemExit(f"Build: paths a to d in order, found {letters}")
    for path in build["paths"][:3]:
        if not 5 <= len(path["steps"]) <= 7:
            raise SystemExit(f"Build path {path['letter']}: five to seven steps")
        if path["prompt"]["id"] not in ids:
            raise SystemExit(f"Build path {path['letter']}: unknown prompt")
    if set(build["paths"][3]) != {"letter", "title", "diy"}:
        raise SystemExit("Build path d: a Where do-it-yourself stops box only")
    # The prompt count is never written down: every page, the PDF, the pack and llms.txt take it from prompts.json.
    count = str(len(prompts))
    book["download"] = {k: v.replace("{prompts}", count) for k, v in book["download"].items()}
    return book, prompts


# ---------- Pages and their order ----------

def all_prompts(n: int) -> str:
    return f"All {n} prompts"


def pages(book: dict, n: int) -> list[dict]:
    """The stepper's items, in order: path, label, the stepper's short label, the kind of page, and the label
    Previous and Next use. Build sits between Phase 2 and Phase 3: it is Phase 3's first step."""
    out = [{"key": "overview", "path": "/start/", "label": "Overview", "kind": "overview", "long": "Overview"}]
    for ph in book["phases"]:
        if ph["slug"] == "prove-it-small":
            b = book["build"]
            out.append({"key": "build", "path": "/start/build/", "label": b["name"], "kind": "build", "long": b["title"]})
        out.append({"key": ph["slug"], "path": f"/start/{ph['slug']}/", "label": ph["name"],
                    "num": str(ph["n"]), "kind": "phase", "phase": ph, "long": f"Phase {ph['n']}: {ph['name']}"})
    out.append({"key": "prompts", "path": "/start/prompts/", "label": "Prompts", "kind": "prompts", "long": all_prompts(n)})
    out.append({"key": "toolkit", "path": "/start/toolkit/", "label": "Toolkit", "kind": "toolkit", "long": "Toolkit"})
    return out


def rel_of(path: str) -> str:
    return path.strip("/") + "/index.html"


def stepper(items: list[dict], current: str) -> str:
    lis = []
    for it in items:
        num = f'<span class="step-n">{t(it["num"])}</span> ' if it.get("num") else ""
        cur = ' aria-current="page"' if it["key"] == current else ""
        lis.append(f'<li><a href="{it["path"]}"{cur}>{num}{t(it["label"])}</a></li>')
    return ('<nav class="stepper" aria-label="Playbook sections">\n<div class="wrap">\n<ol>\n'
            + "\n".join(lis) + "\n</ol>\n</div>\n</nav>")


def prev_next(items: list[dict], current: str) -> str:
    i = next(n for n, it in enumerate(items) if it["key"] == current)
    out = []
    if i > 0:
        p = items[i - 1]
        out.append(f'<a class="pn-prev" href="{p["path"]}"><span class="pn-dir">{ARROW_L} Previous</span>'
                   f'<span class="pn-label">{t(_long(p))}</span></a>')
    if i < len(items) - 1:
        n = items[i + 1]
        out.append(f'<a class="pn-next" href="{n["path"]}"><span class="pn-dir">Next {ARROW_R}</span>'
                   f'<span class="pn-label">{t(_long(n))}</span></a>')
    return '<nav class="prev-next" aria-label="Previous and next">\n' + "\n".join(out) + "\n</nav>"


def _long(it: dict) -> str:
    return it["long"]


# ---------- Shared blocks ----------

def tally(tax: Taxonomy, path: str) -> str:
    return tax.tally_url("download", SLUG, PROBLEM, path)


def download_block(book: dict, tax: Taxonomy, path: str) -> str:
    d = book["download"]
    attrs = tax.attrs("download_request", framework=SLUG, problem=PROBLEM)
    return (
        '<section class="start-download" id="download" aria-labelledby="download-title">\n'
        f'<h2 id="download-title">{t(d["heading"])}</h2>\n'
        f'<p>{t(d["line"])}</p>\n'
        f'<p class="actions"><a class="btn btn-primary" href="{a(tally(tax, path))}"{NEW_TAB}{attrs}>'
        f'{t(d["button"])}{NEW_TAB_NOTE}&nbsp;{ARROW_R}</a></p>\n'
        "</section>"
    )


def head_block(eyebrow: str, h1: str, lede: str, book: dict, extra: str = "") -> str:
    return (
        '<div class="fw-head start-head" id="top">\n'
        f'<p class="eyebrow">{t(eyebrow)}</p>\n<h1>{t(h1)}</h1>\n'
        f'<p class="lede">{t(lede)}</p>\n'
        f'<p class="start-updated">{t(book["updated"])}</p>{extra}\n</div>'
    )


def prompt_card(p: dict, phase: str | None, level: int = 3, print_view: bool = False, tone: str = "") -> str:
    """One prompt: number, title, phase, when to use it, the prompt, what you'll get. The page script adds
    the Copy button after the <pre>; data-phase is the phase the Copy event reports (none on the toolkit).
    tone is the print view's color class."""
    num = f"P{p['number']:02d}"
    data = f' data-prompt="{p["id"]}"' + (f' data-phase="{phase}"' if phase else "")
    if print_view:
        data = ""
    h = f"h{level}"
    return (
        f'<article class="card prompt-card{" " + tone if tone else ""}" id="{p["id"]}"{data}>\n'
        f'<{h} class="prompt-title"><span class="prompt-num">{num}</span> {t(p["title"])}</{h}>\n'
        f'<p class="prompt-phase">{t(p["phase_label"])}</p>\n'
        f'<p class="prompt-when"><strong>When to use it:</strong> {t(p["when"])}</p>\n'
        f'<pre class="fw-prompt prompt-text">{t(p["prompt"])}</pre>\n'
        f'<p class="prompt-get"><strong>What you\'ll get:</strong> {t(p["get"])}</p>\n'
        "</article>"
    )


def deeper_body(topic: dict) -> str:
    out = []
    for b in topic["body"]:
        if "p" in b:
            out.append(f"<p>{t(b['p'])}</p>")
        else:
            out.append("<ul>\n" + "\n".join(f"<li>{t(x)}</li>" for x in b["ul"]) + "\n</ul>")
    return "\n".join(out)


def framework_link(tax: Taxonomy, paths: dict[str, str], slug: str, label: str, location: str,
                   fragment: str = "") -> str:
    attrs = tax.attrs("framework_open", framework=slug, problem=tax.framework_problem(slug), location=location)
    return f'<a href="{a(paths[slug] + fragment)}"{attrs}>{t(label)}</a>'


def help_block(help_: dict, plans: dict, tax: Taxonomy, paths: dict[str, str], location: str) -> str:
    if help_.get("mode") == "full":
        grid = services.pane(plans, tax, paths, location, special=False)
    else:
        grid = services.compact(plans, help_["plans"], tax, location)
    return (
        '<section class="start-help" id="help" aria-labelledby="help-title">\n'
        f'<h2 id="help-title">{t(help_["heading"])}</h2>\n'
        f'<p class="start-help-line">{t(help_["line"])}</p>\n{grid}\n</section>'
    )


def section(sid: str, title: str, inner: str, cls: str = "") -> str:
    return bf.block(sid, title, inner, ("start-block " + cls).strip())


def linked(item: str | dict, print_view: bool = False) -> str:
    """A line of copy, or {"text", "link", "href"}: the link's words, found in the text, become a link to an
    internal page (none in the print view, which shows the words only)."""
    if isinstance(item, str):
        return t(item)
    if "link" not in item:
        return t(item["text"])
    text, link = t(item["text"]), t(item["link"])
    if link not in text:
        raise SystemExit(f"link text {item['link']!r} is not in {item['text']!r}")
    if print_view:
        return text
    if not item["href"].startswith("/start/"):
        raise SystemExit(f"{item['href']}: copy links stay inside the playbook")
    return text.replace(link, f'<a href="{a(item["href"])}">{link}</a>', 1)


def plain(item: str | dict) -> str:
    return item if isinstance(item, str) else item["text"]


def small_team_line(ph: dict) -> str:
    rest = ph["small_team"][len("Small team: "):]
    return f'<p class="start-small"><strong>Small team:</strong> {t(rest)}</p>'


def example_body(blocks: list[dict], print_view: bool = False) -> str:
    """A worked example's blocks: p, h (a run-in heading), ol, ul, and table."""
    out = []
    for b in blocks:
        if "p" in b:
            out.append(f"<p>{t(b['p'])}</p>")
        elif "h" in b:
            out.append(f"<h4>{t(b['h'])}</h4>" if print_view else f'<p class="ex-h"><strong>{t(b["h"])}</strong></p>')
        elif "ol" in b or "ul" in b:
            tag = "ol" if "ol" in b else "ul"
            out.append(f"<{tag}>\n" + "\n".join(f"<li>{t(x)}</li>" for x in b[tag]) + f"\n</{tag}>")
        else:
            tb = b["table"]
            head = "".join(f'<th scope="col">{t(h)}</th>' for h in tb["head"])
            rows = "\n".join("<tr>" + f'<th scope="row">{t(r[0])}</th>' + "".join(f"<td>{t(c)}</td>" for c in r[1:]) + "</tr>"
                             for r in tb["rows"])
            out.append(f'<div class="table-scroll" tabindex="0" role="region" aria-label="{a(tb["head"][0])} table">\n'
                       f'<table class="start-table">\n<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table>\n</div>')
    return "\n".join(out)


def example_html(book: dict, ph: dict) -> str:
    """One collapsed worked example: the invented company's artifact for this step."""
    return ('<section class="start-block start-example" id="example" aria-label="Worked example">\n'
            f'<details class="start-deeper">\n<summary>{t(book["example_name"])}</summary>\n'
            f'<div class="start-deeper-body">\n{example_body(ph["example"])}\n</div>\n</details>\n</section>')


def diy_box(diy: dict, plans: dict, tax: Taxonomy, path: str, level: int, sid: str) -> str:
    """Where do-it-yourself stops: the heading, one line naming the limit, and one compact plan card whose
    button is tracked as diy_stop_click (page and plan)."""
    order = [p["slug"] for p in plans["plans"]]
    if diy["plan"] not in order:
        raise SystemExit(f"{path}: Where do-it-yourself stops names {diy['plan']!r}, not one of the plans")
    i = order.index(diy["plan"])
    p = plans["plans"][i]
    attrs = tax.attrs("diy_stop_click", page=path, plan=p["slug"])
    h = f"h{level}"
    return (
        f'<aside class="start-diy" aria-labelledby="{sid}-title">\n'
        f'<{h} id="{sid}-title" class="start-diy-title">{DIY_TITLE}</{h}>\n'
        f'<p class="start-diy-line">{t(diy["line"])}</p>\n'
        '<div class="plan-grid plan-grid-compact">\n'
        '<article class="card plan plan-compact">\n'
        f"{services._band(p, services.BANDS[i], f'h{level + 1}')}\n"
        f'<p class="plan-outcome">{t(p["outcome"])}</p>\n'
        f'<p class="plan-cta"><a class="btn btn-primary" href="{a(tax.calcom)}"{NEW_TAB}{attrs}>Talk about this'
        f"{NEW_TAB_NOTE}&nbsp;{ARROW_R}</a></p>\n"
        "</article>\n</div>\n</aside>"
    )


def diy_print(diy: dict, plans: dict) -> str:
    p = next(x for x in plans["plans"] if x["slug"] == diy["plan"])
    return (f'<div class="pp-diy">\n<p class="pp-diy-title">{icon("stop")}<strong>{DIY_TITLE}</strong></p>\n<p>{t(diy["line"])}</p>\n'
            f'<p>The plan for this: {t(p["name"])}, {t(p["fee"])}.</p>\n</div>')


# ---------- The page script: Copy buttons and the copy nudge ----------

START_SCRIPT = """/* Adds a Copy prompt button under each prompt, and after the first copy on this page a line
   offering the free pack under that prompt. Without this script nothing is added: each prompt
   stays on the page to select and copy. Nothing is stored. */
(function () {
  var cards = document.querySelectorAll(".prompt-card[data-prompt]");
  if (!cards.length || !window.getSelection || !document.createRange) { return; }
  var shown = false;
  function nudge(card) {
    if (shown) { return; }
    shown = true;
    var p = document.createElement("p");
    p.className = "start-nudge";
    p.appendChild(document.createTextNode(NUDGE.text + " "));
    var link = document.createElement("a");
    link.href = NUDGE.href;
    link.target = "_blank";
    link.rel = "noopener";
    for (var i = 0; i < NUDGE.attrs.length; i++) { link.setAttribute(NUDGE.attrs[i][0], NUDGE.attrs[i][1]); }
    link.appendChild(document.createTextNode(NUDGE.link));
    var note = document.createElement("span");
    note.className = "sr-only";
    note.textContent = " (opens in a new tab)";
    link.appendChild(note);
    p.appendChild(link);
    card.appendChild(p);
  }
  Array.prototype.forEach.call(cards, function (card) {
    var pre = card.querySelector("pre");
    var attrs = COPY[card.id];
    if (!pre || !attrs) { return; }
    var bar = document.createElement("p");
    bar.className = "fw-tools";
    var b = document.createElement("button");
    b.type = "button";
    b.className = "btn btn-small";
    b.textContent = "Copy prompt";
    for (var i = 0; i < attrs.length; i++) { b.setAttribute(attrs[i][0], attrs[i][1]); }
    var status = document.createElement("span");
    status.className = "fw-status";
    status.setAttribute("role", "status");
    function said(ok) {
      status.textContent = ok ? "Prompt copied." : "Copy did not work here. The prompt is selected: press Ctrl+C or Cmd+C.";
      nudge(card);
    }
    function select() {
      var range = document.createRange();
      range.selectNodeContents(pre);
      var sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
    }
    b.addEventListener("click", function () {
      var text = pre.textContent;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { said(true); }, function () { select(); said(false); });
        return;
      }
      select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (err) { ok = false; }
      said(ok);
    });
    bar.appendChild(b);
    bar.appendChild(status);
    pre.parentNode.insertBefore(bar, pre.nextSibling);
  });
})();
"""


def start_script(cards: list[tuple[str, str | None]], book: dict, tax: Taxonomy, path: str) -> str:
    """The script with this page's Copy attributes (checked against the taxonomy) and its nudge link."""
    copy = {}
    for pid, phase in cards:
        props = {"framework": SLUG, "prompt": pid}
        if phase:
            props["phase"] = phase
        copy[pid] = [list(x) for x in tax.props("prompt_copy", **props)]
    d = book["download"]
    nudge = {"text": d["nudge"], "link": d["nudge_link"], "href": tally(tax, path),
             "attrs": [list(x) for x in tax.props("download_request", framework=SLUG, problem=PROBLEM)]}
    return (START_SCRIPT.replace("COPY[", json.dumps(copy, separators=(",", ":")) + "[", 1)
            .replace("NUDGE.", "N.").replace("var shown = false;",
                                              "var shown = false;\n  var N = " + json.dumps(nudge) + ";", 1))


# ---------- Pages ----------

def shell(page_key: str, items: list[dict], title: str, description: str, path: str, header: str,
          footer_line: str, tax: Taxonomy, content: str, script: str = "", noindex: bool = False,
          body_class: str = "start") -> str:
    # The header's Start here link is the current page only on /start/ itself; on the other playbook pages it
    # marks the section the page belongs to (aria-current="true"), and the stepper marks the page.
    if header.count('<a href="/start/" ') != 2:
        raise SystemExit("start pages: the header must hold the Start here link in both navs")
    here = header.replace('<a href="/start/" ', '<a href="/start/" aria-current="%s" ' % ("page" if path == "/start/" else "true"))
    nav = stepper(items, page_key)
    body = bf.page_shell(body_class, here, content, footer_line, script)
    if body.count('<main id="main">\n') != 1:
        raise SystemExit("start pages: no <main> to put the stepper under")
    body = body.replace('<main id="main">\n', f'<main id="main">\n{nav}\n', 1)
    return bf.head(title, description, SITE + path, tax, noindex=noindex) + body


def overview_html(book, prompts, items, plans, tax, paths, header, footer_line) -> str:
    o = book["overview"]
    path = "/start/"
    who = "\n".join(f'<li class="card">\n<p>{t(w)}</p>\n</li>' for w in o["who"])
    how = "\n".join(f"<li>{t(h)}</li>" for h in o["how"])
    rules = "\n".join(f"<li>{t(r)}</li>" for r in o["rules"])
    parts = [
        head_block(o["eyebrow"], book["title"], book["subtitle"], book),
        f'<p class="start-intro">{t(o["intro"])}</p>',
        section("who", o["who_title"], f'<ul class="grid cols-3 start-who">\n{who}\n</ul>'),
        quick_start(o),
        section("how", o["how_title"], f'<ol class="fw-steps">\n{how}\n</ol>'),
        start_diagrams.g1(book, current=None, links=True),
        small_team(o),
        download_block(book, tax, path),
        section("rules", o["rules_title"], f'<ul class="fw-rules">\n{rules}\n</ul>'),
        help_block(o["help"], plans, tax, paths, LOCATIONS["overview"]),
        prev_next(items, "overview"),
    ]
    # The one page script here is the homepage's own for the services pane (services.TABS_JS): tabs on a wide
    # screen, a header a service on a narrow one. Without it the pane is a list of links over every panel.
    return shell("overview", items, f"{book['title']} | Summerville Labs", book["subtitle"] + " " + o["intro"].split(". ")[0] + ".",
                 path, header, footer_line, tax, "\n\n".join(parts), script=services.TABS_JS)


def quick_start(o: dict, print_view: bool = False) -> str:
    q = o["quick_start"]
    steps = "\n".join(f"<li>{linked(x, print_view)}</li>" for x in q["steps"])
    if print_view:
        return f'<h3>{t(q["title"])}</h3>\n<ol>\n{steps}\n</ol>\n<p>{t(q["line"])}</p>'
    return section("quick-start", q["title"], f'<ol class="fw-steps">\n{steps}\n</ol>\n<p class="start-qs-line">{t(q["line"])}</p>',
                   "start-quick")


def small_team(o: dict, print_view: bool = False) -> str:
    st = o["small_team"]
    head = "".join(f'<th scope="col">{t(h)}</th>' for h in st["head"])
    rows = "\n".join(f'<tr><th scope="row">{t(r)}</th><td>{t(v)}</td></tr>' for r, v in st["rows"])
    table = (f'<div class="table-scroll" tabindex="0" role="region" aria-label="{a(st["title"])}">\n'
             f'<table class="start-table start-roles">\n<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table>\n</div>\n'
             f'<p class="start-small-line">{t(st["line"])}</p>')
    if print_view:
        return f'<h3>{t(st["title"])}</h3>\n{table}'
    return section("small-team", st["title"], table)


def build_path(pa: dict, book: dict, by_id: dict, plans: dict, tax: Taxonomy, path: str) -> str:
    """One path of the Build page: Best for, What you need, Steps, The prompt, Done when, Watch out for, and
    Where do-it-yourself stops. Path d is the box only."""
    sid = f"path-{pa['letter']}"
    head = f'<h2 id="{sid}-title"><span class="path-letter">{t(pa["letter"])}.</span> {t(pa["title"])}</h2>'
    box = diy_box(pa["diy"], plans, tax, path, 3, f"{sid}-diy")
    if "steps" not in pa:
        return f'<section class="start-block start-path" id="{sid}" aria-labelledby="{sid}-title">\n{head}\n{box}\n</section>'
    pr = by_id[pa["prompt"]["id"]]
    need = "\n".join(f"<li>{t(x)}</li>" for x in pa["need"])
    steps = "\n".join(f"<li>{linked(x)}</li>" for x in pa["steps"])
    done = "\n".join(f"<li>{t(x)}</li>" for x in pa["done"])
    watch = "\n".join(f"<li>{t(x)}</li>" for x in pa["watch"])
    tone = next(f"ph-{ph['n']}" for ph in book["phases"] if ph["slug"] == "prove-it-small")  # Build is Phase 3's first step
    fig = ("\n" + start_diagrams.get(pa["diagram"], tone)) if pa.get("diagram") else ""
    return (
        f'<section class="start-block start-path" id="{sid}" aria-labelledby="{sid}-title">\n{head}\n'
        f'<p class="path-best"><strong>Best for:</strong> {t(pa["best"])}</p>\n'
        f'<h3>What you need</h3>\n<ul class="path-need">\n{need}\n</ul>\n'
        f'<h3>Steps</h3>\n<ol class="fw-steps">\n{steps}\n</ol>{fig}\n'
        f'<h3>The prompt</h3>\n<p class="path-prompt"><a href="#{pr["id"]}">P{pr["number"]:02d} · {t(pr["title"])}</a>. '
        f'{t(pa["prompt"]["line"])}</p>\n'
        f'<h3>Done when</h3>\n<ul class="start-done">\n{done}\n</ul>\n'
        f'<h3>Watch out for</h3>\n<ul class="fw-rules">\n{watch}\n</ul>\n'
        f"{box}\n</section>"
    )


def build_html(book, prompts, items, plans, tax, paths, header, footer_line) -> str:
    b = book["build"]
    path = "/start/build/"
    by_id = {p["id"]: p for p in prompts}
    if sum(1 for pa in b["paths"] if pa.get("diy")) > DIY_MAX:
        raise SystemExit(f"Build: at most {DIY_MAX} Where do-it-yourself stops boxes")
    before = "\n".join(f"<li>{t(x)}</li>" for x in b["before"])
    ready = (
        '<ul class="grid cols-2 start-one">\n'
        f'<li class="card">\n<h3>Who\'s involved</h3>\n<p>{t(b["who"])}</p>\n{small_team_line(b)}\n</li>\n'
        f'<li class="card">\n<h3>{t(b["before_title"])}</h3>\n<ul>\n{before}\n</ul>\n</li>\n</ul>'
    )
    choose = "\n".join(f'<li><a href="#path-{pa["letter"]}"><span class="path-letter">{t(pa["letter"])}.</span> {t(pa["title"])}</a></li>'
                       for pa in b["paths"])
    cards = [prompt_card(by_id[pid], b["slug"]) for pid in b["prompts"]]
    parts = [
        head_block(b["eyebrow"], b["title"], b["purpose"], book, "\n" + start_diagrams.g1(book, current="prove-it-small")),
        section("before", "Before you start", ready),
        example_html(book, b),
        section("paths", "Pick your path", f'<p>{linked(b["intro"])}</p>\n<ul class="start-paths">\n{choose}\n</ul>'),
        *[build_path(pa, book, by_id, plans, tax, path) for pa in b["paths"]],
        section("prompts", "Prompts for this step", '<div class="prompt-cards">\n' + "\n".join(cards) + "\n</div>"),
        download_block(book, tax, path),
        prev_next(items, "build"),
    ]
    script = start_script([(pid, b["slug"]) for pid in b["prompts"]], book, tax, path)
    title = f"{b['title']} | {book['name']}"
    return shell("build", items, title, b["purpose"], path, header, footer_line, tax, "\n\n".join(parts), script)


def phase_html(ph, book, prompts, items, plans, tax, paths, header, footer_line) -> str:
    path = f"/start/{ph['slug']}/"
    loc = LOCATIONS["phase"]
    eyebrow = f"PHASE {ph['n']} · DAYS {ph['days'][0]} TO {ph['days'][1]}"
    do = "\n".join(f"<li>{linked(x)}</li>" for x in ph["do"])
    ev = "\n".join(f"<li>{t(x)}</li>" for x in ph["gate"]["evidence"])
    one = (
        '<ul class="grid cols-2 start-one">\n'
        f'<li class="card">\n<h3>Who\'s involved</h3>\n<p>{t(ph["who"])}</p>\n{small_team_line(ph)}\n</li>\n'
        f'<li class="card">\n<h3>What you do</h3>\n<ol>\n{do}\n</ol>\n</li>\n'
        f'<li class="card">\n<h3>What you produce</h3>\n<p>{t(ph["produce"])}</p>\n</li>\n'
        f'<li class="card start-gate">\n<h3>The gate</h3>\n<p class="gate-name">{t(ph["gate_name"])}</p>\n'
        f'<p class="gate-q">{t(ph["gate"]["question"])}</p>\n<p class="gate-ev">Evidence:</p>\n<ul>\n{ev}\n</ul>\n</li>\n'
        "</ul>"
    )
    cards = [prompt_card(prompts[int(pid[1:]) - 1], ph["slug"]) for pid in ph["prompts"]]
    mistakes = "\n".join(f"<li>{t(x)}</li>" for x in ph["mistakes"])
    deeper = "\n".join(
        f'<details class="start-deeper">\n<summary>{t(d["title"])}</summary>\n<div class="start-deeper-body">\n'
        f"{deeper_body(d)}\n</div>\n</details>" for d in ph["deeper"]
    )
    related = "\n".join(
        f"<li>{framework_link(tax, paths, r['framework'], r['label'], loc, r.get('fragment', ''))}</li>"
        for r in ph["related"]
    )
    diy = []
    if ph.get("diy"):
        diy = ['<section class="start-block" id="diy" aria-label="' + DIY_TITLE + '">\n'
               + diy_box(ph["diy"], plans, tax, path, 2, "diy") + "\n</section>"]
    parts = [
        head_block(eyebrow, ph["name"], ph["purpose"], book, "\n" + start_diagrams.g1(book, current=ph["slug"])),
        section("one-page", "On one page", one),
        example_html(book, ph),
        *diy,
        '<section class="start-block start-diagrams" id="diagrams" aria-label="Diagrams">\n'
        + "\n".join(start_diagrams.get(k, f"ph-{ph['n']}") for k in ph["diagrams"]) + "\n</section>",
        section("prompts", "Prompts for this phase", '<div class="prompt-cards">\n' + "\n".join(cards) + "\n</div>"),
        download_block(book, tax, path),
        section("mistakes", "Common mistakes", f'<ul class="fw-rules">\n{mistakes}\n</ul>'),
        section("deeper", "Go deeper", deeper),
        section("related", "Related free frameworks", f'<ul class="start-related">\n{related}\n</ul>'),
        help_block(ph["help"], plans, tax, paths, loc),
        prev_next(items, ph["slug"]),
    ]
    script = start_script([(pid, ph["slug"]) for pid in ph["prompts"]], book, tax, path)
    title = f"Phase {ph['n']}: {ph['name']} | {book['name']}"
    return shell(ph["slug"], items, title, ph["purpose"], path, header, footer_line, tax, "\n\n".join(parts), script)


def prompts_html(book, prompts, items, tax, header, footer_line) -> str:
    path = "/start/prompts/"
    pp = book["prompts_page"]
    tips = "\n".join(f"<li>{t(x)}</li>" for x in pp["tips"])
    groups, used = [], []
    steps = []
    for ph in book["phases"]:
        if ph["slug"] == "prove-it-small":
            steps.append(("build", "build", f"{book['build']['name']} · Phase 3, first step"))
        steps.append((ph["slug"], f"phase-{ph['n']}", f"Phase {ph['n']} · {ph['name']}"))
    for slug, sid, title in steps:
        mine = [p for p in prompts if p["phases"] and p["phases"][0] == slug and p["phase_label"] != "All phases"]
        if not mine:
            continue
        cards = "\n".join(prompt_card(p, slug) for p in mine)
        used += [(p["id"], slug) for p in mine]
        groups.append(section(sid, title, f'<div class="prompt-cards">\n{cards}\n</div>'))
    rest = [p for p in prompts if p["id"] not in {u[0] for u in used}]
    for label in ("All phases", "Toolkit"):
        mine = [p for p in rest if p["phase_label"] == label]
        if mine:
            groups.append(section(re.sub(r"\W+", "-", label.lower()), label,
                                  '<div class="prompt-cards">\n' + "\n".join(prompt_card(p, None) for p in mine) + "\n</div>"))
            used += [(p["id"], None) for p in mine]
    parts = [
        head_block(book["name"].upper(), "Prompt library", pp["intro"], book),
        section("tips", pp["tips_title"], f'<ol class="fw-steps">\n{tips}\n</ol>'),
        *groups,
        download_block(book, tax, path),
        prev_next(items, "prompts"),
    ]
    script = start_script(used, book, tax, path)
    return shell("prompts", items, f"Prompt library | {book['name']}",
                 f"{all_prompts(len(prompts))} of the free AI Launch Playbook, grouped by phase, ready to paste into Claude or another AI assistant.",
                 path, header, footer_line, tax, "\n\n".join(parts), script)


def toolkit_inner(book: dict, prompts: list[dict], tax: Taxonomy | None, paths: dict[str, str],
                  location: str, print_view: bool = False) -> list[str]:
    k = book["toolkit"]
    r = k["readiness"]
    rows = "\n".join(
        f'<tr><th scope="row">{t(a_)}</th><td>{t(one)}</td><td>{t(three)}</td><td>{t(five)}</td></tr>'
        for a_, one, three, five in r["rows"]
    )
    table = (
        f'<div class="table-scroll" tabindex="0" role="region" aria-label="{a(r["title"])}">\n<table class="start-table">\n'
        "<thead><tr><th scope=\"col\">Area</th><th scope=\"col\">1</th><th scope=\"col\">3</th><th scope=\"col\">5</th></tr></thead>\n"
        f"<tbody>\n{rows}\n</tbody>\n</table>\n</div>"
    )
    hl = "h3" if print_view else "h2"
    parts = [f'<section class="start-block start-score" id="readiness" aria-labelledby="readiness-title">\n'
             f'<{hl} id="readiness-title">{t(r["title"])} <span class="tag-phase">{t(r["phase"])}</span></{hl}>\n'
             f'<p>{t(r["line"])}</p>\n{table}\n</section>']
    for sc in k["scorecards"]:
        sid = re.sub(r"\W+", "-", sc["title"].lower()).strip("-")
        parts.append(f'<section class="start-block start-score" id="{sid}" aria-labelledby="{sid}-title">\n'
                     f'<{hl} id="{sid}-title">{t(sc["title"])} <span class="tag-phase">{t(sc["phase"])}</span></{hl}>\n'
                     f'<p>{t(sc["text"])}</p>\n</section>')
    if not print_view:
        for p in prompts:
            if p["phase_label"] == "Toolkit":
                parts.append(section(f"{p['id']}-card", f"Prompt {p['number']}", prompt_card(p, None)))
    dl = lambda pairs: '<dl class="start-dl">\n' + "\n".join(  # noqa: E731
        f"<div><dt>{t(x)}</dt><dd>{t(y)}</dd></div>" for x, y in pairs) + "\n</dl>"
    rules = []
    for rule in k["rules"]:
        text = t(rule["text"])
        if rule.get("link") and not print_view:
            if rule.get("framework"):
                link = framework_link(tax, paths, rule["framework"], rule["link"], location)
            else:
                link = (f'<a href="{a(rule["href"])}"{NEW_TAB}{tax.attrs("outbound_click", target="reference")}>'
                        f'{t(rule["link"])}{NEW_TAB_NOTE}</a>')
            if t(rule["link"]) not in text:
                raise SystemExit(f"toolkit rule: link text {rule['link']!r} is not in the rule")
            text = text.replace(t(rule["link"]), link, 1)
        elif rule.get("link"):
            url = SITE + paths[rule["framework"]] if rule.get("framework") else rule["href"]
            href = pdf_link(paths[rule["framework"]]) if rule.get("framework") else url
            text += f' <a class="pp-url" href="{a(href)}">{t(url)}</a>'
        rules.append(f"<li>{text}</li>")
    for sid, title, inner in (
        ("templates", k["templates_title"], dl(k["templates"])),
        ("glossary", k["glossary_title"], dl(k["glossary"])),
        ("rules", f'{k["rules_title"]} · {k["rules_asof"]}', '<ul class="fw-rules">\n' + "\n".join(rules) + "\n</ul>"),
    ):
        parts.append(f'<section class="start-block" id="{sid}" aria-labelledby="{sid}-title">\n'
                     f'<{hl} id="{sid}-title">{t(title)}</{hl}>\n{inner}\n</section>')
    return parts


def toolkit_html(book, prompts, items, tax, paths, header, footer_line) -> str:
    path = "/start/toolkit/"
    k = book["toolkit"]
    parts = [
        head_block(book["name"].upper(), "Toolkit", k["intro"], book),
        *toolkit_inner(book, prompts, tax, paths, LOCATIONS["toolkit"]),
        download_block(book, tax, path),
        prev_next(items, "toolkit"),
    ]
    script = start_script([(p["id"], None) for p in prompts if p["phase_label"] == "Toolkit"], book, tax, path)
    return shell("toolkit", items, f"Toolkit | {book['name']}",
                 "Scorecards, templates, a glossary, and the rules that may apply, to use with the free AI Launch Playbook.",
                 path, header, footer_line, tax, "\n\n".join(parts), script)


# ---------- The print view (the PDF's source) ----------

# Each section of the PDF has its own page style (CSS named pages): a colored strip with the section's name at
# the top and the footer below, drawn by the browser on every page the section takes. The phase colors are
# style.css tokens, read from there so they are written once.
PDF_UTM = "?utm_source=playbook-pdf"  # on every summervillelabs.com link in the PDF, so Umami can tell PDF visits apart
GLANCE_ID, GLANCE_TITLE = "pp-glance", "{days} days at a glance"
BOOK_BUTTON = "Book a 30-minute call"


def token(name: str) -> str:
    """A color from style.css's first :root block."""
    css = (ROOT / "style.css").read_text(encoding="utf-8")
    m = re.search(rf"^  {re.escape(name)}: (#[0-9a-f]{{6}});$", css, re.M)
    if not m:
        raise SystemExit(f"style.css: no {name} token")
    return m.group(1)


def pdf_link(path: str, fragment: str = "") -> str:
    """The address of one of the site's own pages, as a link in the PDF carries it."""
    return SITE + path + PDF_UTM + fragment


def days_of(book: dict) -> int:
    return book["phases"][-1]["days"][1]


def tone_of(slugs: list[str], book: dict) -> str:
    """The color class of a prompt: its first phase's color (Build uses Phase 3's), or navy for one that belongs
    to every phase or to none."""
    if not slugs or len(slugs) == len(book["phases"]):
        return "ph-n"
    by = {ph["slug"]: ph["n"] for ph in book["phases"]}
    by["build"] = by["prove-it-small"]
    return f"ph-{by[slugs[0]]}"


# Small line icons, drawn here; decoration only (the label beside each says what it is).
ICONS = {
    "people": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-4 2.6-6.3 6-6.3s6 2.3 6 6.3"/><path d="M15.2 5.2a3 3 0 0 1 0 5.7M17.4 14.3c2.2.8 3.6 2.8 3.6 5.7"/>',
    "do": '<path d="M9.5 6H21M9.5 12H21M9.5 18H21"/><path d="M3 6l1.4 1.4L7 4.6M3 12l1.4 1.4L7 10.6M3 18l1.4 1.4L7 16.6"/>',
    "page": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "gate": '<path d="M12 2.8 21.2 12 12 21.2 2.8 12z"/><path d="M8.4 12.2l2.5 2.5 4.8-5"/>',
    "stop": '<path d="M8 2.8h8L21.2 8v8L16 21.2H8L2.8 16V8z"/><path d="M12 7.4v5.8M12 16.4v.2"/>',
    "cross": '<circle cx="12" cy="12" r="9.2"/><path d="M8.7 8.7l6.6 6.6M15.3 8.7l-6.6 6.6"/>',
    "prompt": '<path d="M3 4.5h18v12.2H11l-4.6 3.8v-3.8H3z"/><path d="M7.5 9h9M7.5 12.4h5.6"/>',
}


def icon_defs() -> str:
    return ('<svg class="pp-defs" width="0" height="0" aria-hidden="true" focusable="false">\n' + "\n".join(
        f'<symbol id="ic-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items()) + "\n</svg>")


def icon(name: str) -> str:
    if name not in ICONS:
        raise SystemExit(f"no icon {name!r}")
    return f'<svg class="pp-ic" aria-hidden="true" focusable="false"><use href="#ic-{name}"/></svg>'


def prompt_list(pids: list[str], prompts: list[dict]) -> str:
    """The prompts a phase uses, each a link to its card in the Prompts section."""
    out = []
    for pid in pids:
        p = prompts[int(pid[1:]) - 1]
        out.append(f'<li><a href="#{p["id"]}"><span class="prompt-num">P{p["number"]:02d}</span> · {t(p["title"])}</a></li>')
    return "<ul class=\"pp-plist\">\n" + "\n".join(out) + "\n</ul>"


def page_css(book: dict, sections: list[tuple[str, str, str]]) -> str:
    """The PDF's page styles: one named page per section (id, running label, color class)."""
    ink, muted, link = token("--ink"), "#4b5563", "#0b5f56"
    sans = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'
    q = lambda x: '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'  # noqa: E731
    foot = f"{BOOK_TITLE} · {SITE.split('//')[1]}/start/"
    out = [
        "@page {", "  size: Letter;", "  margin: 10mm 0 16mm;",
        f"  @top-left {{ width: 100%; padding: 0 16mm; font: 700 8.5pt {sans}; text-align: left; vertical-align: middle;"
        f" background: {ink}; color: #ffffff; }}",
        f"  @bottom-left {{ content: {q(foot)}; padding: 0 0 4mm 16mm; font: 8pt {sans}; color: {link}; vertical-align: middle; }}",
        f'  @bottom-right {{ content: "Page " counter(page) " of " counter(pages); padding: 0 16mm 4mm 0; font: 8pt {sans};'
        f" color: {muted}; vertical-align: middle; }}",
        "}",
        "@page cover { margin: 0; @top-left { content: none; } @bottom-left { content: none; } @bottom-right { content: none; } }",
    ]
    rules = []
    for sid, label, tone in sections:
        name = sid.replace("pp-", "book-")
        extra = ""
        if tone == "example":  # the appendix: a tinted band on every page, so nobody reads it as their own plan
            extra = f" background: #dbe3f0; color: {ink};"
        elif tone != "ph-n":
            extra = f" background: {token('--ph' + tone[-1])}; color: {ink};"
        body = f"@top-left {{ content: {q(label)};{extra} }}"
        if tone == "example":
            side = '{ content: ""; background: #dbe3f0; }'
            body = (f"margin-left: 6mm; @top-left-corner {side} @left-top {side} @left-middle {side} @left-bottom {side} @bottom-left-corner {side}"
                    f" @bottom-left {{ padding-left: 10mm; }} @top-left {{ content: {q(label)}; width: 70%; padding-left: 10mm;{extra} }} @top-right {{ content: \"Example\"; width: 30%;"
                    f" padding: 0 16mm 0 0; font: 700 8.5pt {sans}; text-align: right; vertical-align: middle;{extra} }}")
        if sid == "pp-help":  # the closing page: the cover's navy, edge to edge
            body += (f" background: {ink}; @bottom-left {{ color: #ffffff; }} @bottom-right {{ color: #ffffff; }}")
        out.append(f"@page {name} {{ {body} }}")
        rules.append(f"  #{sid} {{ page: {name}; }}")
    return "\n".join(out) + "\n@media print {\n  .pp-title { page: cover; }\n" + "\n".join(rules) + "\n}"


def glance(book: dict) -> str:
    """The whole journey on one page: the five phases and the Build step, each with its days, what it produces,
    its gate and its page, all from the playbook's own words. Build is Phase 3's first step, so the two share
    Phase 3's days and gate, and their rows are joined."""
    b = book["build"]
    page = lambda sid: f'<a href="#{sid}"><span class="toc-page" data-for="{sid}"></span></a>'  # noqa: E731
    rows = []
    for ph in book["phases"]:
        sid = f"pp-{ph['slug']}"
        build = ph["slug"] == "prove-it-small"
        span = ' rowspan="2"' if build else ""
        days = f'<td class="gl-days"{span}>Days {ph["days"][0]} to {ph["days"][1]}</td>'
        gate = f'<td class="gl-gate"{span}>{icon("gate")}<span>{t(ph["gate_name"])}</span></td>'
        if build:
            rows.append(
                f'<tr class="ph-{ph["n"]} gl-first">{days}<th scope="row"><span class="gl-part">{t(b["eyebrow"].capitalize())}</span>'
                f'<a href="#pp-build">{t(b["title"])}</a></th><td class="gl-out">{t(b["purpose"])}</td>'
                f'{gate}<td class="gl-page">{page("pp-build")}</td></tr>')
            days = gate = ""
        rows.append(
            f'<tr class="ph-{ph["n"]}">{days}<th scope="row"><a href="#{sid}">Phase {ph["n"]}: {t(ph["name"])}</a></th>'
            f'<td class="gl-out">{t(ph["produce"])}</td>{gate}<td class="gl-page">{page(sid)}</td></tr>')
    return (f'<section class="pp-glance" id="{GLANCE_ID}" aria-labelledby="{GLANCE_ID}-title">\n'
            f'<h2 id="{GLANCE_ID}-title">{t(GLANCE_TITLE.format(days=days_of(book)))}</h2>\n'
            '<div class="table-scroll" tabindex="0" role="region" aria-labelledby="' + GLANCE_ID + '-title">\n'
            '<table class="gl">\n<thead><tr><th scope="col">Days</th><th scope="col">Phase</th><th scope="col">What you produce</th>'
            '<th scope="col">Gate</th><th scope="col">Page</th></tr></thead>\n<tbody>\n' + "\n".join(rows)
            + "\n</tbody>\n</table>\n</div>\n</section>")


def plans_table(plans: dict) -> str:
    rows = []
    for p in plans["plans"]:
        # the fee column is each plan's fee line, as the homepage shows it (tools/services.py fee_line); a plan
        # sold in tiers has a row for each
        for x in p["tiers"] or [p]:
            name = p["name"] if x is p else f'{p["name"]}: {x["name"]}'
            rows.append(f'<tr><th scope="row">{t(name)}</th><td>{t(x["format"])}</td>'
                        f'<td>{t(x["fee"])}</td><td>{t(x["outcome"])}</td></tr>')
    # wrapped like the toolkit's table: on a narrow screen the table scrolls inside itself, not the page
    return ('<div class="table-scroll" tabindex="0" role="region" aria-label="Plans">\n'
            '<table class="start-table pp-plans">\n<thead><tr><th scope="col">Plan</th><th scope="col">Format</th>'
            '<th scope="col">Fee</th><th scope="col">Outcome</th></tr></thead>\n<tbody>\n'
            + "\n".join(rows) + "\n</tbody>\n</table>\n</div>")


def print_html(book, prompts, items, plans, tax, paths, header, footer_line) -> str:
    path = "/start/print/"
    o = book["overview"]
    b = book["build"]
    # every section in order: its id, its name in the contents, its running label, its color
    toc = [("pp-overview", book["title"], book["title"], "ph-n")]
    for ph in book["phases"]:
        if ph["slug"] == "prove-it-small":
            toc.append(("pp-build", b["title"], f"Phase {ph['n']} · {b['title']}", f"ph-{ph['n']}"))
        toc.append((f"pp-{ph['slug']}", f"Phase {ph['n']}: {ph['name']}", f"Phase {ph['n']} · {ph['name']}", f"ph-{ph['n']}"))
    company = book["example_name"].split(": ", 1)[1]
    every = all_prompts(len(prompts))
    toc += [("pp-toolkit", "Toolkit", "Toolkit", "ph-n"), ("pp-prompts", every, every, "ph-n"),
            ("pp-example", EXAMPLE_TITLE, f"{EXAMPLE_TITLE} · {company}", "example"),
            ("pp-help", o["help"]["heading"], o["help"]["heading"], "ph-n")]
    toc_html = "\n".join(f'<li class="{tone if tone != "example" else "ph-n"}"><a href="#{sid}"><span class="toc-label">{t(label)}</span>'
                         f'<span class="toc-page" data-for="{sid}"></span></a></li>' for sid, label, _, tone in toc)
    glance_title = GLANCE_TITLE.format(days=days_of(book))
    css = page_css(book, [("pp-toc", "Contents", "ph-n"), (GLANCE_ID, glance_title, "ph-n"),
                          *[(sid, running, tone) for sid, _, running, tone in toc]])
    facts = f"Free · {days_of(book)} days · {len(book['phases'])} phases · {len(prompts)} prompts"
    parts = [
        '<section class="pp-title" aria-labelledby="pp-h1">\n'
        '<img class="pp-art" src="/img/art/hero.svg" alt="" width="1200" height="800">\n'
        '<p class="pp-brand"><img src="/favicon.svg" alt="" width="64" height="64">Summerville Labs</p>\n'
        '<div class="pp-cover">\n'
        f'<p class="eyebrow">{t(book["nav_label"])}</p>\n<h1 id="pp-h1">{t(book["name"])}</h1>\n'
        f'<p class="lede">{t(book["subtitle"])}</p>\n<p class="pp-facts">{t(facts)}</p>\n</div>\n'
        f'<div class="pp-cover-foot">\n<p class="pp-credit">{t(book["print_credit"])}</p>\n'
        f'<p class="start-updated">{t(book["updated"])}</p>\n</div>\n{icon_defs()}\n</section>',
        f'<nav class="pp-toc" id="pp-toc" aria-labelledby="pp-toc-title">\n<h2 id="pp-toc-title">Contents</h2>\n<ol>\n{toc_html}\n</ol>\n</nav>',
        glance(book),
    ]
    who = "\n".join(f"<li>{t(w)}</li>" for w in o["who"])
    how = "\n".join(f"<li>{t(h)}</li>" for h in o["how"])
    rules = "\n".join(f"<li>{t(r)}</li>" for r in o["rules"])
    parts.append(
        '<section class="pp-sec ph-n" id="pp-overview" aria-labelledby="pp-overview-title">\n'
        f'<div class="pp-open">\n<p class="eyebrow">{t(o["eyebrow"])}</p>\n<h2 id="pp-overview-title">{t(book["title"])}</h2>\n'
        f'<p class="lede">{t(book["subtitle"])}</p>\n</div>\n<p class="pp-intro">{t(o["intro"])}</p>\n'
        f'<h3>{t(o["who_title"])}</h3>\n<ul>\n{who}\n</ul>\n<div class="pp-quick">\n{quick_start(o, print_view=True)}\n</div>\n'
        f'<h3>{t(o["how_title"])}</h3>\n<ol>\n{how}\n</ol>\n'
        f'{start_diagrams.g1(book, current=None, links=False)}\n<div class="pp-keep">\n{small_team(o, print_view=True)}\n</div>\n'
        f'<div class="pp-keep">\n<h3>{t(o["rules_title"])}</h3>\n<ul>\n{rules}\n</ul>\n</div>\n</section>'
    )
    for ph in book["phases"]:
        tone = f"ph-{ph['n']}"
        if ph["slug"] == "prove-it-small":
            parts.append(build_print(b, prompts, plans, book, tone))
        do = "\n".join(f"<li>{linked(x, print_view=True)}</li>" for x in ph["do"])
        mistakes = "\n".join(f"<li>{t(x)}</li>" for x in ph["mistakes"])
        deeper = "\n".join(f'<div class="pp-deeper">\n<h4>{t(d["title"])}</h4>\n{deeper_body(d)}\n</div>' for d in ph["deeper"])
        related = "\n".join(
            f'<li>{t(r["label"])}: <a class="pp-url" href="{a(pdf_link(paths[r["framework"]], r.get("fragment", "")))}">'
            f'{t(SITE + paths[r["framework"]] + r.get("fragment", ""))}</a></li>' for r in ph["related"])
        sid = f"pp-{ph['slug']}"
        parts.append(
            f'<section class="pp-sec {tone}" id="{sid}" aria-labelledby="{sid}-title">\n'
            f'<div class="pp-open">\n<p class="eyebrow">PHASE {ph["n"]} · DAYS {ph["days"][0]} TO {ph["days"][1]}</p>\n'
            f'<h2 id="{sid}-title">{t(ph["name"])}</h2>\n<p class="lede">{t(ph["purpose"])}</p>\n</div>\n'
            f'<div class="pp-one" style="--who: {who_width(ph)}%">\n'
            f'<div class="pp-card pp-who">\n<h3>{icon("people")}Who\'s involved</h3>\n<p>{t(ph["who"])}</p>\n{small_team_line(ph)}\n</div>\n'
            f'<div class="pp-card pp-do">\n<h3>{icon("do")}What you do</h3>\n<ol>\n{do}\n</ol>\n</div>\n'
            f'<div class="pp-card pp-make">\n<h3>{icon("page")}What you produce</h3>\n<p>{t(ph["produce"])}</p>\n</div>\n'
            f"{gate_print(ph)}\n</div>\n"
            + (diy_print(ph["diy"], plans) + "\n" if ph.get("diy") else "")
            + figures_print(ph, tone) +
            f'<div class="pp-prompts">\n<h3>{icon("prompt")}Prompts for this phase</h3>\n{prompt_list(ph["prompts"], prompts)}\n</div>\n'
            f'<div class="pp-mistakes">\n<h3>{icon("cross")}Common mistakes</h3>\n<ul>\n{mistakes}\n</ul>\n</div>\n</div>\n'
            f'<h3>Go deeper</h3>\n<div class="pp-deep">\n{deeper}\n</div>\n'
            f'<div class="pp-related">\n<h3>Related free frameworks</h3>\n<ul>\n{related}\n</ul>\n</div>\n</section>'
        )
    parts.append(
        '<section class="pp-sec ph-n" id="pp-toolkit" aria-labelledby="pp-toolkit-title">\n'
        f'<div class="pp-open">\n<h2 id="pp-toolkit-title">Toolkit</h2>\n<p class="lede">{t(book["toolkit"]["intro"])}</p>\n</div>\n'
        + "\n".join(toolkit_inner(book, prompts, None, paths, "", print_view=True)) + "\n</section>"
    )
    parts.append(
        '<section class="pp-sec ph-n" id="pp-prompts" aria-labelledby="pp-prompts-title">\n'
        f'<div class="pp-open">\n<h2 id="pp-prompts-title">{every}</h2>\n<p class="lede">{t(book["prompts_page"]["intro"])}</p>\n</div>\n'
        f'<div class="pp-quick">\n<h3>{t(book["prompts_page"]["tips_title"])}</h3>\n<ol>\n'
        + "\n".join(f"<li>{t(x)}</li>" for x in book["prompts_page"]["tips"]) + "\n</ol>\n</div>\n"
        + "\n".join(prompt_card(p, None, level=3, print_view=True, tone=tone_of(p["phases"], book)) for p in prompts) + "\n</section>"
    )
    parts.append(example_print(book))
    book_attrs = tax.attrs("book_click", location=LOCATIONS["overview"])
    parts.append(
        '<section class="pp-sec pp-close" id="pp-help" aria-labelledby="pp-help-title">\n'
        '<img class="pp-art" src="/img/art/hero.svg" alt="" width="1200" height="800">\n'
        f'<h2 id="pp-help-title">{t(o["help"]["heading"])}</h2>\n<p class="lede">{t(o["help"]["line"])}</p>\n'
        f'<p class="pp-fee">Every project is a fixed fee, agreed after a free 30-minute call.</p>\n'
        f"{plans_table(plans)}\n"
        f'<p class="pp-cta"><a class="pp-btn" href="{a(tax.calcom)}"{book_attrs}>{BOOK_BUTTON}</a></p>\n'
        f'<p class="pp-book">Book a 30-minute call: <a class="pp-url" href="{a(tax.calcom)}"{book_attrs}>{t(tax.calcom)}</a></p>\n'
        f'<div class="pp-close-foot">\n<p class="fw-license">{bf.license_html(tax)}</p>\n'
        f'<p class="pp-source">The playbook online: <a class="pp-url" href="{a(pdf_link("/start/"))}">{t(SITE)}/start/</a></p>\n</div>\n</section>'
    )
    page = shell("print", items, f"{book['name']} (print view) | Summerville Labs",
                 f"{book['name']} on one page, for printing and the PDF.", path, header, footer_line, tax,
                 "\n\n".join(parts), noindex=True, body_class="start start-print")
    sheet = '<link rel="stylesheet" href="/style.css">\n'
    if page.count(sheet) != 1:
        raise SystemExit("print view: no stylesheet link to put the page styles after")
    return page.replace(sheet, f"{sheet}<style>\n{css}\n</style>\n", 1)


def who_width(ph: dict) -> int:
    """How wide the left column of a phase's cards is (a percentage), so that Who's involved and What you produce
    together come out about as tall as What you do beside them, and no card has a large empty box."""
    left = len(ph["who"]) + len(ph["small_team"]) + len(ph["produce"]) + 300  # 300: the headings and the paddings
    right = sum(len(plain(x)) for x in ph["do"]) + 150
    return max(31, min(58, round(100 * left / (left + right))))


def figures_print(ph: dict, tone: str) -> str:
    """A phase's diagrams, then the opening of the block its prompts and mistakes sit in. A narrow diagram with no
    other narrow one to share its row sits in that block, beside them."""
    keys = list(ph["diagrams"])
    narrow = [k for k in keys if k in start_diagrams.NARROW]
    beside = [keys.pop()] if len(narrow) % 2 and keys[-1] in start_diagrams.NARROW else []
    draw = lambda ks: "".join(start_diagrams.get(k, tone) + "\n" for k in ks)  # noqa: E731
    out = f'<div class="pp-figs">\n{draw(keys)}</div>\n' if keys else ""
    return out + f'<div class="pp-pair{" pp-trio" if beside else ""}">\n{draw(beside)}'


def gate_print(ph: dict) -> str:
    """The gate: its name and question, then the evidence as a checklist (the boxes are drawn by the stylesheet)."""
    ev = "\n".join(f"<li>{t(x)}</li>" for x in ph["gate"]["evidence"])
    return (f'<div class="pp-card pp-gate">\n<h3>{icon("gate")}The gate</h3>\n<p class="gate-name">{t(ph["gate_name"])}</p>\n'
            f'<p class="gate-q">{t(ph["gate"]["question"])}</p>\n<p class="gate-ev">Evidence:</p>\n<ul class="pp-check">\n{ev}\n</ul>\n</div>')


EXAMPLE_TITLE = "A worked example"


def build_print(b: dict, prompts: list[dict], plans: dict, book: dict, tone: str) -> str:
    """The Build page in the print view: the same parts, plain, with the plan named in each box."""
    by_id = {p["id"]: p for p in prompts}
    before = "\n".join(f"<li>{t(x)}</li>" for x in b["before"])
    out = [
        f'<section class="pp-sec {tone}" id="pp-build" aria-labelledby="pp-build-title">\n'
        f'<div class="pp-open">\n<p class="eyebrow">{t(b["eyebrow"])}</p>\n<h2 id="pp-build-title">{t(b["title"])}</h2>\n'
        f'<p class="lede">{t(b["purpose"])}</p>\n</div>\n'
        '<div class="pp-one pp-two">\n'
        f'<div class="pp-card pp-who">\n<h3>{icon("people")}Who\'s involved</h3>\n<p>{t(b["who"])}</p>\n{small_team_line(b)}\n</div>\n'
        f'<div class="pp-card pp-have">\n<h3>{icon("do")}{t(b["before_title"])}</h3>\n<ul class="pp-check">\n{before}\n</ul>\n</div>\n</div>\n'
        f'<p>{linked(b["intro"], print_view=True)}</p>'
    ]
    for pa in b["paths"]:
        out.append(f'<div class="pp-path">\n<h3 class="pp-path-title">{t(pa["letter"])}. {t(pa["title"])}</h3>')
        if "steps" in pa:
            pr = by_id[pa["prompt"]["id"]]
            li = lambda xs: "\n".join(f"<li>{t(plain(x))}</li>" for x in xs)  # noqa: E731
            out.append(
                f'<p class="pp-best"><strong>Best for:</strong> {t(pa["best"])}</p>\n'
                f'<div class="pp-need">\n<h4>What you need</h4>\n<ul>\n{li(pa["need"])}\n</ul>\n</div>\n'
                f'<h4>Steps</h4>\n<ol class="pp-steps">\n{li(pa["steps"])}\n</ol>'
                + ("\n" + start_diagrams.get(pa["diagram"], tone) if pa.get("diagram") else "") + "\n"
                f'<div class="pp-use">\n<h4>{icon("prompt")}The prompt</h4>\n<p><a href="#{pr["id"]}"><span class="prompt-num">P{pr["number"]:02d}</span>'
                f' · {t(pr["title"])}</a>. {t(pa["prompt"]["line"])}</p>\n</div>\n'
                f'<div class="pp-pair">\n<div class="pp-done">\n<h4>Done when</h4>\n<ul class="pp-check">\n{li(pa["done"])}\n</ul>\n</div>\n'
                f'<div class="pp-mistakes">\n<h4>{icon("cross")}Watch out for</h4>\n<ul>\n{li(pa["watch"])}\n</ul>\n</div>\n</div>'
            )
        out.append(diy_print(pa["diy"], plans) + "\n</div>")
    out.append(f'<div class="pp-prompts">\n<h3>{icon("prompt")}Prompts for this step</h3>\n{prompt_list(b["prompts"], prompts)}\n</div>\n</section>')
    return "\n".join(out)


def example_print(book: dict) -> str:
    """The appendix: the invented company's artifact for every step, in the playbook's order."""
    steps = []
    for ph in book["phases"]:
        if ph["slug"] == "prove-it-small":
            steps.append((f"Build: {book['build']['title']}", book["build"]["example"]))
        steps.append((f"Phase {ph['n']}: {ph['name']}", ph["example"]))
    body = "\n".join(f'<div class="pp-ex">\n<h3>{t(title)}</h3>\n{example_body(ex, print_view=True)}\n</div>' for title, ex in steps)
    return ('<section class="pp-sec ph-n" id="pp-example" aria-labelledby="pp-example-title">\n'
            f'<div class="pp-open">\n<p class="eyebrow">APPENDIX</p>\n<h2 id="pp-example-title">{EXAMPLE_TITLE}</h2>\n'
            f'<p class="lede">{t(book["example_name"])}. Invented names; every number is labeled Example.</p>\n</div>\n'
            f"{body}\n</section>")


# ---------- The prompt pack ----------

def prompt_pack(book: dict, prompts: list[dict], tax: Taxonomy) -> str:
    lines = [f"# {book['name']}: the {len(prompts)} prompts", "", f"{book['subtitle']}", "",
             book["prompts_page"]["intro"], ""]
    for p in prompts:
        lines += [f"## P{p['number']:02d} · {p['title']}", "", p["phase_label"], "",
                  f"When to use it: {p['when']}", "", f"What you'll get: {p['get']}", "",
                  "```text", p["prompt"], "```", ""]
    lines += ["---", "", bf.LICENSE_TEXT, "", f"Source: {SITE}/start/prompts/", ""]
    return "\n".join(lines)


# ---------- Build ----------

def build(header: str, footer_line: str, tax: Taxonomy, paths: dict[str, str], plans: dict) -> dict[str, str]:
    """Every HTML and Markdown output of the playbook (the PDF is rendered separately)."""
    book, prompts = load()
    items = pages(book, len(prompts))
    out = {"start/index.html": overview_html(book, prompts, items, plans, tax, paths, header, footer_line)}
    for ph in book["phases"]:
        out[rel_of(f"/start/{ph['slug']}/")] = phase_html(ph, book, prompts, items, plans, tax, paths, header, footer_line)
    out["start/build/index.html"] = build_html(book, prompts, items, plans, tax, paths, header, footer_line)
    out["start/prompts/index.html"] = prompts_html(book, prompts, items, tax, header, footer_line)
    out["start/toolkit/index.html"] = toolkit_html(book, prompts, items, tax, paths, header, footer_line)
    out[PRINT_FILE] = print_html(book, prompts, items, plans, tax, paths, header, footer_line)
    out[PACK_FILE] = prompt_pack(book, prompts, tax)
    return out


# ---------- The PDF ----------

# The running header and footer are the print view's own page styles (page_css). The browser's footer template is
# used for one thing they cannot do: an empty link over the footer's text, so the address there can be clicked.
FOOTER = (f'<div style="width:100%;height:11mm;padding:0 0 0 16mm;font-size:8px;"><a href="{SITE}/start/{PDF_UTM}" '
          'style="display:block;width:76mm;height:6mm;"></a></div>')


def render_pdf(site_root: Path, out_pdf: Path) -> None:
    """Render start/print/ from site_root into out_pdf. Two passes: the first finds the page each
    section starts on, the second writes those numbers into the table of contents."""
    import functools
    import http.server
    import socketserver
    import threading

    from playwright.sync_api import sync_playwright

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):  # noqa: D401
            pass

    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site_root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/start/print/"
    # tagged: headings, reading order and the language reach the PDF; outline: bookmarks from the headings
    opts = dict(format="Letter", prefer_css_page_size=True, print_background=True, display_header_footer=True,
                tagged=True, outline=True, header_template="<span></span>", footer_template=FOOTER)
    try:
        with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
            browser = p.chromium.launch()
            page = browser.new_page()
            # Only this server: the Umami tag and anything else outside it is not loaded.
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url.split("/start/")[0]) else r.abort())
            page.goto(url, wait_until="load")
            page.emulate_media(media="print")
            page.evaluate("t => { document.title = t; }", BOOK_TITLE)  # the PDF's document title
            ids = page.eval_on_selector_all(".toc-page", "els => els.map(e => e.dataset.for)")
            first = Path(tmp) / "first.pdf"
            page.pdf(path=str(first), **opts)
            numbers = section_pages(first)
            page.evaluate("nums => document.querySelectorAll('.toc-page').forEach(e => { e.textContent = nums[e.dataset.for] || ''; })",
                          {k: str(v) for k, v in numbers.items()})
            missing = [i for i in ids if i not in numbers]
            if missing:
                raise SystemExit(f"PDF: no page found for {missing}")
            page.pdf(path=str(out_pdf), **opts)
            browser.close()
    finally:
        srv.shutdown()


def pdf_pages(pdf: Path) -> int:
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", info).group(1))


def pdf_text(pdf: Path) -> str:
    return subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout


def section_pages(pdf: Path) -> dict[str, int]:
    """The page each linked section starts on, from the PDF's own link destinations."""
    out = subprocess.run(["pdfinfo", "-dests", str(pdf)], capture_output=True, text=True, check=True).stdout
    return {m.group(2): int(m.group(1)) for m in re.finditer(r'^\s*(\d+) \[.*\] "([^"]+)"$', out, re.M)}


def check_pdf() -> list[str]:
    """Render the PDF from the committed site and compare it with the committed PDF."""
    committed = ROOT / PDF_FILE
    if not committed.exists():
        return [f"missing: {PDF_FILE}"]
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "fresh.pdf"
        render_pdf(ROOT, fresh)
        problems = []
        if pdf_pages(fresh) != pdf_pages(committed):
            problems.append(f"differs: {PDF_FILE} has {pdf_pages(committed)} pages, a fresh render {pdf_pages(fresh)}")
        if pdf_text(fresh) != pdf_text(committed):
            problems.append(f"differs: {PDF_FILE} text (pdftotext) differs from a fresh render")
        return problems


def main(argv: list[str]) -> int:
    if "--pdf" in argv:
        render_pdf(ROOT, ROOT / PDF_FILE)
        print(f"wrote {PDF_FILE}: {pdf_pages(ROOT / PDF_FILE)} pages, {(ROOT / PDF_FILE).stat().st_size} bytes")
        return 0
    if "--check" in argv:
        status = bf.check(bf.build())
        problems = check_pdf()
        for p in problems:
            print(p)
        print(f"{PDF_FILE}: " + ("FAIL" if problems else f"OK, {pdf_pages(ROOT / PDF_FILE)} pages, text matches a fresh render"))
        return 1 if status or problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
