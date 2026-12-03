# summerville-labs-web

The website for [summervillelabs.com](https://summervillelabs.com): the Summerville Labs homepage and the privacy policy for Summerville Labs Assistant, an internal tool that is not offered to the public.

Plain HTML and one stylesheet, published with GitHub Pages from the `main` branch. The homepage has one small inline script for progressive enhancement only (fade-in on scroll and the stat count-up); every page reads fully with JavaScript off. No trackers, analytics, cookies, external fonts, CDNs or third-party requests.

| File | What it is |
|---|---|
| `index.html` | Homepage |
| `privacy.html`, `privacy/index.html` | The privacy policy. Both hold the same text, so `/privacy` and `/privacy.html` both load. Only the relative links differ (`../` in the folder copy). |
| `404.html` | Page-not-found page. Its links start with `/` because GitHub Pages shows it at any address. |
| `style.css` | The only stylesheet, shared by the homepage, the privacy policy and the 404 page |
| `favicon.svg` | The SL monogram icon |
| `og.png` | The 1200 by 630 preview image for link cards |
| `CNAME` | The custom domain for GitHub Pages |
| `.nojekyll` | Tells GitHub Pages to publish the files as they are, without a Jekyll build |

When the policy changes, edit both privacy files the same way and update the effective date.
