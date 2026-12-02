# summerville-labs-web

The website for [summervillelabs.com](https://summervillelabs.com): the Summerville Labs homepage and the privacy policy for Summerville Labs Assistant, a private assistant that is not offered to the public.

Plain HTML and one stylesheet, published with GitHub Pages from the `main` branch. No JavaScript, trackers, analytics, external fonts or CDNs.

| File | What it is |
|---|---|
| `index.html` | Homepage |
| `privacy.html`, `privacy/index.html` | The privacy policy. Both hold the same text, so `/privacy` and `/privacy.html` both load. Only the relative links differ (`../` in the folder copy). |
| `404.html` | Page-not-found page. Its links start with `/` because GitHub Pages shows it at any address. |
| `style.css` | The only stylesheet |
| `CNAME` | The custom domain for GitHub Pages |
| `.nojekyll` | Tells GitHub Pages to publish the files as they are, without a Jekyll build |

When the policy changes, edit both privacy files the same way and update the effective date.
