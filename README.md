# summerville-labs-web

The website for [summervillelabs.com](https://summervillelabs.com): the Summerville Labs homepage and the privacy policy for Summerville Labs Assistant, an internal tool that is not offered to the public.

Plain HTML and one stylesheet, published with GitHub Pages from the `main` branch. The homepage has one small inline script for progressive enhancement only (sending old `/#mission`, `/#method`, `/#build`, `/#work`, `/#credentials` and `/#compliance` links on to the About page, closing the mobile menu, fade-in on scroll and the stat count-up; with JavaScript off those old links open the top of the homepage) and a JSON-LD data block; every page reads fully with JavaScript off. The framework pages have one small inline script that adds the Copy prompt and Print buttons.

The one third-party script is Umami Cloud's cookieless analytics (one deferred tag, on every page except the privacy pages, kept off on any host but summervillelabs.com by `data-domains`). Tally forms and Cal.com booking are plain links that open in a new tab, never embeds. The site's own code sets no cookies and stores nothing in the browser; Umami's script writes nothing either and only reads one opt-out flag (`umami.disabled`) from browser storage. No advertising trackers, external fonts or CDNs.

| File | What it is |
|---|---|
| `index.html` | Homepage: the hero, the problems as image tiles (each opens to say more), the track record, who I work with, services, engagement, frameworks, products (kits in the lab), FAQ and contact |
| `about/index.html` | The About page (`/about/`): why Summerville Labs exists (mission and vision), the method, how I build, compliance, selected builds and credentials. Generated from `src/about.html.in` (not `.html`, so GitHub Pages does not serve the bare source as a page) |
| `img/art/` | The tile and hero pictures: abstract SVG drawn by `tools/art.py`, decoration only (`alt=""`). Generated |
| `privacy.html`, `privacy/index.html` | The privacy policy. Both hold the same text, so `/privacy` and `/privacy.html` both load. Only the relative links differ (`../` in the folder copy). |
| `404.html` | Page-not-found page. Its links start with `/` because GitHub Pages shows it at any address. |
| `style.css` | The only stylesheet, shared by every page |
| `favicon.svg` | The SL monogram icon |
| `og.png` | The 1200 by 630 preview image for link cards |
| `launch-gate-checklist.html` | The launch gate checklist, the flagship free framework, served at `/launch-gate-checklist` and `/launch-gate-checklist.html`. Generated |
| `frameworks/` | The hub (`frameworks/index.html`, served at `/frameworks/`) and the other six free frameworks. Generated |
| `for/` | The buyer pages: `for/accounting-firms/`, `for/acquirers/` and `for/partners/` (each an `index.html`, served at `/for/<slug>/`), linked from the homepage's "Who I work with" section. Generated |
| `downloads/` | Each framework as self-contained Markdown, with a prompt for Claude or another AI assistant, and `downloads/index.html`, the list the Tally form's thank-you page links to (noindex, not in the nav or sitemap, disallowed in `robots.txt`). Generated |
| `src/frameworks/` | The single source of truth: one JSON file per framework, plus `hub.json`. Optional fields: `faq` (a list of `{q, a}`: a "Questions people ask" section of native `<details>`, a FAQPage JSON-LD block in that page's head, and the same questions in the Markdown; the build refuses JSON-LD that does not parse or does not match the page); `legal_note` with `law_source` (`{label, url}`) and `last_reviewed` (`YYYY-MM-DD`), shown under the lede and at the top of the Markdown; `see_also` (a one-line link to another framework); `item_columns` (renames the check table's columns); `own_lenses` (the checks are not the six operations lenses, so the page has no lens diagram) |
| `src/buyers/` | One JSON file per buyer page: heading, lede, the problems in the buyer's words, the services that fit (their format and price are read from the homepage service cards), and the frameworks to start with. The homepage FAQ price list, the JSON-LD `makesOffer` and `llms.txt` repeat each price by hand; the build refuses to run if any of them differs from the card's format pill, so change a price in all four places together |
| `src/about.html.in` | The About page's content. The build wraps it in the site header and footer, writes diagram D1 between its markers and adds the analytics attributes (`tag_page` in `tools/tracking.py`) |
| `src/analytics/` | `taxonomy.json`: the problem areas, the Umami events and their properties, the framework, service and kit mappings, and the buyer pages. `endpoints.json`: the Umami, Tally and Cal.com addresses |
| `tools/build_frameworks.py` | Writes every generated file from the JSON (standard library only), including the buyer pages (`buyer_html`), puts the Umami tag in `index.html` and `404.html`, and writes the homepage's kits block, diagrams and tracking attributes; `--check` fails if a committed file has drifted; `--plan` prints the homepage tracking plan |
| `tools/diagrams.py` | The seven diagrams (D1 to D7) as hand-written inline SVG partials: the method flow on the About page and the engagement flow on the homepage (between their `generated: diagram` markers), the five lenses on the hub and every operations framework page, and the tiers, action ladder, scorecard bands and integration phases. Colors come from the stylesheet's variables, so they print dark on white; every word drawn is also on the page as text |
| `tools/art.py` | Draws the abstract tile and hero pictures from fixed rules and a seed taken from each name, so every build writes the same bytes (standard library only) |
| `tools/tracking.py` | The only code that writes a `data-umami-event` attribute; it refuses any event, property or value not in `taxonomy.json` |
| `sitemap.xml`, `robots.txt` | The sitemap (homepage, the About page, the frameworks, the buyer pages, privacy policy) and the crawler rules that point to it |
| `llms.txt` | A plain-text summary of the site for AI tools |
| `CNAME` | The custom domain for GitHub Pages |
| `.nojekyll` | Tells GitHub Pages to publish the files as they are, without a Jekyll build (so the Markdown downloads are served raw) |
| `.gitignore` | Keeps mission briefs and notes out of this public repo |

When the policy changes, edit both privacy files the same way and update the effective date.

Analytics labels live only in `src/analytics/taxonomy.json`: never type an event name or slug into a page. On the homepage, write the link with its plain `href` and let the generator add the attributes. The homepage leads with a problems section (`#problems`): one card per taxonomy problem, marked `data-problem="<slug>"`, each naming the service that fits (a link to that service card's `svc-<slug>` id) and its free frameworks; the "other" card offers a conversation. The build refuses a missing or repeated problem, a service link that does not land on its card, or a stray link, and a booking link in that section reports the card's problem. When the policy changes for this website, edit the "This website" section of both privacy files; the Summerville Labs Assistant section must stay byte-identical (Google's verification depends on it).

To change a framework, edit its JSON in `src/frameworks/`, run `python3 tools/build_frameworks.py`, and commit the JSON with every file it rewrites. `python3 tools/build_frameworks.py --check` must exit 0 before a push.
