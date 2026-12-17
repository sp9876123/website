# Technical description

## Architecture

A static site generator in plain Python (no dependencies) turns structured content into plain
HTML pages. There is no server-side code and no database, so the output can be hosted anywhere
that serves files: GitHub Pages, Hostinger, Netlify, an S3 bucket and so on.

```
content/en.json, content/pl.json   all copy, one file per language, identical structure
config.json                        GA4 measurement ID, public site URL
scripts/build.py                   renders every page × language × variant into docs/
scripts/make_icons.py              draws the browser-tab icons from the Loyartis three-dot mark
scripts/fetch_fonts.py             one-off: downloads the web fonts so they are self-hosted
assets/css/base.css                shared layout and components (mobile-first)
assets/css/a.css | b.css | c.css   the three design variants
assets/js/site.js                  menu, language memory, scroll effects, cookie consent, GA4, contact form
assets/fonts/                      self-hosted fonts (latin + latin-ext for Polish)
assets/img/                        photos and the Loyartis logo
docs/                              build output – this is what gets published
```

All three variants share the same HTML structure. Each one has its own stylesheet and its own
home-page hero, so a design can be chosen without touching the content.

## Languages (EN / PL)

- English pages: `docs/<variant>/<page>.html`. Polish pages: `docs/<variant>/pl/<page>.html`.
- Every page has an `EN / PL` switch in the header, in the mobile menu and in the footer. It
  links to the **same page** in the other language and keeps the `#section` anchor.
- The visitor's choice is remembered (`localStorage`, key `loyartis_lang`). On a first visit to
  the English home page, a browser set to Polish is sent to the Polish version once.
- `<html lang>`, `og:locale` and, when `site_url` is set, `canonical` and `hreflang` alternates
  are filled in per language for search engines.
- To add a language: copy `content/en.json` to `content/<code>.json`, translate it, and add the
  code to `LANGS` in `scripts/build.py` (the switch is currently built for two languages).

## Browser-tab icon (favicon)

Built from the Loyartis logo's three dots (red, grey, black):

- `favicon.ico` (16/32/48 px) for every browser, including older ones
- `favicon.svg`, which switches the black dot to white when the browser is in dark mode
- `favicon-32.png`, `apple-touch-icon.png` (iPhone home screen), `icon-512.png` and a web manifest

Regenerate with `python scripts/make_icons.py`.

## Responsive design

Mobile-first CSS with breakpoints at 640, 960 and 1200 px. Below 960 px the navigation becomes a
full-screen menu behind a round menu button. Headline sizes use `clamp()`, so they scale smoothly
with the screen width. Photos reveal with a wipe and a black-and-white to colour tone shift when they scroll into view,
large photos have a light parallax, and headings slide in (all in `site.js` + `base.css`).
Animations are switched off for visitors who ask their system for reduced motion.

## Cookies and Google Analytics 4

`site.js` implements a consent banner and Google Consent Mode v2 in **basic mode**: Google's
script is not loaded at all until the visitor opts in.

1. On every page load the default consent is set to `denied` for analytics and ads.
2. With no stored choice, the banner offers *Accept all*, *Necessary only* and *Settings*.
3. The choice is stored in `localStorage` (`loyartis_consent`, versioned). The *Cookie settings*
   link in the footer reopens the banner at any time.
4. If analytics is accepted and `config.json` has a `ga_measurement_id`, the site sends
   `consent update analytics_storage=granted` and loads `gtag.js`.
5. If consent is withdrawn, consent is set back to `denied` and the `_ga*` cookies are removed.

Necessary storage (language, consent choice) does not need consent under the GDPR/ePrivacy rules,
because the site needs it to work as the visitor expects.

To raise the consent version (for example after adding a new cookie category), increase
`CONSENT_VERSION` in `site.js`. Everyone then sees the banner again.

## Contact form

There is no backend yet. The form validates the fields, then opens the visitor's email app with a
ready message to `info@loyartis.com`, and shows the confirmation text. To receive submissions
directly instead, point the form at a form service (e.g. Formspree, Basin, or your hosting
provider's form handler) or a small serverless function, and replace the `submit` handler in
`site.js`.

## Adding a blog later

The generator was built so a blog fits in without changing the design:

- Posts as Markdown files in `content/blog/en/` and `content/blog/pl/` (front matter: title,
  date, summary, cover image, slug), rendered to `docs/<variant>/blog/...` by a new `p_blog()`
  page type plus an RSS feed (`feed.xml`) per language.
- For non-technical editing, add a git-based editor such as Decap CMS (free, an `/admin` page
  with a visual editor that commits the Markdown files) or a hosted headless CMS (Sanity,
  Contentful, Storyblok) that triggers a rebuild on publish.
- Automatic LinkedIn posts: an automation tool (Zapier, Make or similar) watches the blog's RSS
  feed and posts each new article to the Loyartis company page. The alternative is LinkedIn's
  own API, which requires an approved developer app.

## Performance and privacy

- No third-party requests before consent: fonts are self-hosted and there are no external
  scripts, embeds or CDNs.
- Images are lazy-loaded below the fold. The hero image is loaded with high priority.
- Pages are plain HTML and CSS with about 8 KB of JavaScript, so there is no framework to load.
