# summerville-labs-web

The website for [summervillelabs.com](https://summervillelabs.com): the Summerville Labs homepage and the privacy policy for Summerville Labs Assistant, an internal tool that is not offered to the public.

Plain HTML and one stylesheet, published with GitHub Pages from the `main` branch. The homepage has one small inline script for progressive enhancement only (closing the mobile menu, fade-in on scroll and the stat count-up) and a JSON-LD data block; every page reads fully with JavaScript off. No trackers, analytics, cookies, external fonts, CDNs or third-party requests.

| File | What it is |
|---|---|
| `index.html` | Homepage |
| `privacy.html`, `privacy/index.html` | The privacy policy. Both hold the same text, so `/privacy` and `/privacy.html` both load. Only the relative links differ (`../` in the folder copy). |
| `404.html` | Page-not-found page. Its links start with `/` because GitHub Pages shows it at any address. |
| `style.css` | The only stylesheet, shared by every page |
| `favicon.svg` | The SL monogram icon |
| `og.png` | The 1200 by 630 preview image for link cards |
| `launch-gate-checklist.html` | The launch gate checklist, the flagship free framework, served at `/launch-gate-checklist` and `/launch-gate-checklist.html`. Generated |
| `frameworks/` | The hub (`frameworks/index.html`, served at `/frameworks/`) and the other four free frameworks. Generated |
| `downloads/` | Each framework as self-contained Markdown, with a prompt for Claude or another AI assistant. Generated |
| `src/frameworks/` | The single source of truth: one JSON file per framework, plus `hub.json` |
| `tools/build_frameworks.py` | Writes every generated file from the JSON (standard library only); `--check` fails if a committed file has drifted |
| `sitemap.xml`, `robots.txt` | The sitemap (homepage, the frameworks, privacy policy) and the crawler rules that point to it |
| `llms.txt` | A plain-text summary of the site for AI tools |
| `CNAME` | The custom domain for GitHub Pages |
| `.nojekyll` | Tells GitHub Pages to publish the files as they are, without a Jekyll build (so the Markdown downloads are served raw) |
| `.gitignore` | Keeps mission briefs and notes out of this public repo |

When the policy changes, edit both privacy files the same way and update the effective date.

To change a framework, edit its JSON in `src/frameworks/`, run `python3 tools/build_frameworks.py`, and commit the JSON with every file it rewrites. `python3 tools/build_frameworks.py --check` must exit 0 before a push.
