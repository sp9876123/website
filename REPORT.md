# Report – Loyartis website, three design variants

Date: 17 December 2026

## What was delivered

Three complete design variants of the new Loyartis website, built on one shared content base taken
from the copy document "Loyartis – website copy" (English and Polish versions):

| | Variant A – Light & Bold | Variant B – Navy & Serif | Variant C – Fresh & Optimistic |
|---|---|---|---|
| Feel | Bright, photographic, energetic | Corporate-consulting, confident | Light, cheerful, optimistic |
| Typography | Inter Tight, very large, tight spacing | DM Sans Light + Instrument Serif italic accents | Inter, navy with red accent words |
| Signature elements | Full-screen photo hero with "Insight. Execution. Devotion.", floating pill menu, red accent tile | Arched photo frame, animated line art, light/dark section rhythm | Loyartis blue-grey background (#F4F6FC), drifting colour glows, colour-coded stats and icons, text that lights up while you scroll |

Each variant has seven pages in both languages: Home, Services (with anchors per service), Our
approach, About us, Projects (three case studies), Contact (form + details) and Privacy & cookie
policy. That makes 42 pages in total. Open `docs/index.html` to compare them side by side.

## Requirements checklist

| Requirement | Status |
|---|---|
| Three design variants to choose from | Done: `docs/a`, `docs/b`, `docs/c`, plus a chooser page |
| Content from the copy document | Done: all EN and PL copy in `content/en.json` and `content/pl.json`. Editorial notes and unfinished placeholders are not published |
| English / Polish switch | Done: header, mobile menu and footer. It opens the same page in the other language, remembers the choice, and a Polish browser is sent to PL on the first visit |
| Loyartis logo in the browser tab | Done: favicon from the logo's three dots (ICO, SVG with dark-mode support, PNG, Apple touch icon) on every page |
| Mobile display | Checked, see below |
| No mention of other websites in the technical and context docs | Done. `scripts/check.py` fails the build check if a reference-site name appears anywhere in the repository |
| Cookie support | Built but **switched off for Google Analytics** until a GA4 ID is added (see "Cookies and Google Analytics" below) |

## How it was verified

- **Automated** (`python scripts/check.py`): 42 pages present, correct `lang` on each page, favicon
  links on each page, language switch pointing to the other language on each page. All 1,728 internal
  links and assets resolve, including `#anchors`. EN and PL content files have identical
  structure. No placeholders and no reference-site names anywhere. Result: **all checks passed**.
- **Mobile (375 × 812 px, iPhone-size)**: all 42 pages loaded and measured. None scrolls
  sideways. Visually checked: home hero (EN and PL), full-screen menu (opens, closes, language
  switch inside), services, projects, about and contact pages, and the cookie banner. Fixed during
  testing: the menu button now sits at the right edge, and the full-screen menu was getting cut
  off by the header's blur effect. The cookie banner now hides while the menu is open.
- **Desktop (1000–1280 px)**: every home-page section of all three variants reviewed. Fixed during
  testing: the hero text overlapped at mid widths (A), and the 4-step process now uses a 1/2/4
  column grid.
- **Cookie flow**, tested with a dummy GA ID: before consent there is no Google script and
  no cookies, and consent defaults to *denied*. *Accept all* loads GA4 and grants analytics.
  *Cookie settings → untick → Save* sets it back to denied and removes `_ga` cookies.
- **Contact form**: empty required fields are flagged and focused. A valid form opens the email
  app addressed to info@loyartis.com.

Not tested: real iOS Safari and Android devices (the tests used a mobile-size browser
viewport). Please also open the chooser page on your own phone.

## Cookies and Google Analytics – how to integrate

How it works now: the site has its own lightweight consent banner (Accept all / Necessary only /
Settings) and uses **Google Consent Mode v2 in basic mode**. Google Analytics is not loaded at all
until a visitor accepts analytics. There is no Google Analytics ID in `config.json` yet, so no
tracking happens today.

To switch Google Analytics on:

1. In [Google Analytics](https://analytics.google.com) create a **GA4 property** for Loyartis
   (time zone Poland, currency PLN or EUR), then *Admin → Data streams → Web* with your domain.
2. Copy the **Measurement ID** (`G-XXXXXXXXXX`) into `config.json` → `ga_measurement_id`,
   run `python scripts/build.py`, and publish.
3. Recommended GA settings for the GDPR: *Data retention* 14 months, *Google signals* off
   (you don't need advertising features), and accept Google's data processing terms in *Admin →
   Account settings*.
4. Finish the privacy policy (currently a marked draft). It should name Google Ireland as the
   processor, the purpose (visit statistics), the retention period, and the data transfer to the
   US under the EU-US Data Privacy Framework. Have it reviewed by your lawyer or DPO.
5. Check it works: open the site, accept cookies, and look at *GA → Reports → Realtime*.

When to choose something else:
- If you later run **Google Ads remarketing** in the EU, Google requires a *Google-certified
  consent platform* (e.g. Cookiebot, CookieYes, Usercentrics). Replace this banner with one of those.
- If your marketing team wants **Google Tag Manager**, load the GTM container instead of `gtag.js`
  in `site.js` and keep the same consent calls. GTM then reads them.

## Answers to your questions

### 1. Can we add a blog later? How are posts entered? Can they go to LinkedIn automatically?

**Yes.** The site generator is ready for it: a blog is one more page type (list + article pages,
in EN and PL, in the chosen design), plus an RSS feed.

How posts could be entered, from simplest to most comfortable:

| Option | How editors write | Cost | Good for |
|---|---|---|---|
| Markdown files in GitHub | Edit a text file in the GitHub web editor, then the site rebuilds | Free | Occasional posts by one person |
| **Decap CMS** (recommended) | A visual editor at `yoursite/admin` with fields for title, text, image, EN/PL. It saves into GitHub automatically | Free | Small team, no technical skills needed |
| Hosted headless CMS (Sanity, Storyblok, Contentful) | A polished web app, with scheduling and roles | Free tier, then paid | Several authors, frequent posts |

**LinkedIn:** yes, it can be automatic. The usual way is an automation tool (Zapier, Make or
similar) that watches the blog's RSS feed and publishes each new post on the Loyartis company
page (title, summary, link and image), optionally only after someone approves it. LinkedIn's own
API can do the same, but it needs an approved developer app, so the automation tool is the
practical choice.

### 2. Can you add cookie support, and how should it be integrated with Google Analytics?

Yes. Cookie support is built in all three variants, with Google Analytics deliberately left
switched off until you add your Measurement ID. The integration steps are in the section
"Cookies and Google Analytics – how to integrate" above. Nothing tracks visitors until
step 2 there is done and a visitor clicks *Accept all*.

## Open points before going live

Content from the copy document that still needs facts or decisions:
- Company address and registration details (footer and contact page; PL draft asks for them).
- Response time on the contact page (PL draft: "1–2 business days").
- Our story: year founded, origin, milestones. Other team members or expert network (section hidden for now).
- Marcin Sobek's personal LinkedIn URL (`content/*.json` → `about.team.people[0].linkedin`).
- Permission to show each client name publicly. Client logos are shown as text names for now.
  Add logo files if approved.
- Links to the original sources of the three market statistics (BCG, Think with Google, Capgemini).
- Confirm the two suggested services (Customer research & analytics, Technology selection &
  launch testing).
- The headline "Five principles behind every project" (Approach page) and short section labels
  were added, because the document had no heading there.

Technical:
- Photos are free Unsplash placeholders. Replace them with Loyartis photography where possible.
- The contact form uses the visitor's email app. Connect a form service if you want submissions
  delivered directly.
- Set `site_url` in `config.json` once the domain is known (enables canonical/hreflang SEO tags).
- Privacy & cookie policy text is a draft for legal review.

## Revision 2 (17 December 2026)

- Variant C redesigned: the loyartis.com background colour as the main canvas, optimistic accent
  colours (red, sun yellow, sky blue, mint) and full-colour photography.
- Less space between sections in all three variants (roughly a third less).
- New animations in all three variants:
  - Photos wipe in as you scroll to them and shift from black-and-white to full colour.
  - Hero photos fade in from muted tones and move with a gentle parallax.
  - Section headings slide in.
  - All motion is switched off for visitors who ask their system for reduced motion.
- Re-checked: all automated checks pass; all 42 pages fit a 375px phone screen without sideways
  scrolling; visual review at phone, tablet and 1280px desktop widths.

## Recommendation

All three variants are complete and on equal footing, so the choice is about brand feel:
- **A** is the warmest and most human. It fits the copy's "friendly, inviting, warm" tone best.
- **B** reads as the most established consultancy.
- **C** is the most cheerful. It reuses the background colour of the current loyartis.com, so it feels closest to the existing brand.

My suggestion is **Variant A**. Elements from the others, such as B's italic accent words, can be
borrowed into it.

REMAKE COMPLETE
