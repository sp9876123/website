# Loyartis website

New bilingual (English / Polish) website for **Loyartis Consulting**, built as three alternative
designs on one shared content base, so the team can pick one design to take forward.

| Variant | Look | English | Polski |
|---|---|---|---|
| **A – Light & Bold** | White canvas, oversized headlines, floating pill navigation, rounded photo cards | `docs/a/` | `docs/a/pl/` |
| **B – Navy & Serif** | Deep navy, light sans-serif type with italic serif accents, flowing line art | `docs/b/` | `docs/b/pl/` |
| **C – Fresh & Optimistic** | The light blue-grey Loyartis background, cheerful accent colours, colour photos, text that lights up while scrolling | `docs/c/` | `docs/c/pl/` |

`docs/index.html` is a small chooser page that links to all three.

**Live preview:** <https://sp9876123.github.io/website/> (GitHub Pages, published from `main` → `/docs`).

Every variant has the same pages: Home, Services, Our approach, About us, Projects, Contact and a
Privacy & cookie policy, in both languages (7 pages × 2 languages × 3 variants = 42 pages).

## View it

**On your computer:** open a terminal in this folder and run

```
python -m http.server 8000 --directory docs
```

then open <http://localhost:8000>.

**Online (GitHub Pages):** in the repository on GitHub go to *Settings → Pages*, choose
*Deploy from a branch*, branch `main`, folder `/docs`, and save. The site appears at
`https://<github-user>.github.io/website/` after a minute.

## Change the text

All copy lives in two files, one per language, with the same structure:

- `content/en.json`
- `content/pl.json`

Edit the text, then rebuild (next section). Page titles and meta descriptions for search engines
are under `"pages"`; interface labels (menu, cookie banner, form labels) are under `"ui"`.

## Rebuild

Requires Python 3.9+ and nothing else.

```
python scripts/build.py
```

This regenerates every page in `docs/`. Commit and push `docs/` to publish.

## Settings – `config.json`

| Key | What it does |
|---|---|
| `ga_measurement_id` | Your Google Analytics 4 ID (`G-XXXXXXXXXX`). Empty = no analytics at all. GA only ever loads after a visitor accepts analytics cookies. |
| `site_url` | Final public address, e.g. `https://www.loyartis.com`. Enables canonical and `hreflang` links for SEO. |

More detail for developers: [TECHNICAL.md](TECHNICAL.md). Status, checks and open points: [REPORT.md](REPORT.md).

## Credits

Photos: [Unsplash](https://unsplash.com) (free Unsplash License), used as placeholders until
Loyartis' own photography is available. Fonts: Inter, Inter Tight, DM Sans and Instrument Serif
(SIL Open Font License), self-hosted.
