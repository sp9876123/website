"""Loyartis static site generator.

Reads content/en.json and content/pl.json and renders every page, in both languages, for each
design variant in VARIANTS. Output goes to docs/ (ready for GitHub Pages or any static host):

  docs/index.html            variant chooser
  docs/<v>/<page>.html       English
  docs/<v>/pl/<page>.html    Polish
  docs/assets/...            shared CSS, JS, fonts, images, icons

Run:  python scripts/build.py
"""
import html, json, pathlib, shutil, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
LANGS = ["en", "pl"]
PAGES = ["index", "services", "approach", "about", "projects", "contact", "privacy"]
NAV = ["home", "services", "approach", "about", "projects", "contact"]
PAGE_KEY = {"index": "home"}  # file name -> content key

VARIANTS = {
    "a": {"name": "Variant A", "label": "Light & Bold", "theme": "#ffffff",
          "desc": "Bright and photographic. Oversized headlines, a floating pill navigation and rounded photo cards."},
    "b": {"name": "Variant B", "label": "Navy & Serif", "theme": "#0b1533",
          "desc": "Deep navy with light sans-serif type and italic serif accents. Confident, corporate-consulting feel."},
    "c": {"name": "Variant C", "label": "Fresh & Optimistic", "theme": "#f4f6fc",
          "desc": "The light blue-grey Loyartis canvas with cheerful accent colours, colour photography and text that lights up as you scroll."},
}

PAGE_IMG = {"services": "workshop-notes.jpg", "approach": "sticky-table.jpg", "about": "sunlit-office.jpg",
            "projects": "window-shopping.jpg"}

e = lambda s: html.escape(str(s), quote=True)


def acc(text, n=2):
    """Wrap the last n words of a headline in <span class="acc"> (styled differently per variant)."""
    words = str(text).split(" ")
    if len(words) <= n + 1:
        n = 1
    head, tail = " ".join(words[:-n]), " ".join(words[-n:])
    return f'{e(head)} <span class="acc">{e(tail)}</span>' if head else f'<span class="acc">{e(tail)}</span>'


LOGO = ('<svg class="logo" viewBox="0 0 200 60" role="img" aria-label="Loyartis">'
        '<circle cx="72" cy="11" r="7" fill="#c00"/><circle cx="92" cy="11" r="7" fill="#aaa"/>'
        '<circle cx="112" cy="11" r="7" class="logo__k"/>'
        '<text x="2" y="52" textLength="196" lengthAdjust="spacing">LOYARTIS</text></svg>')

ARROW = '<svg class="ico-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg>'

ICONS = [  # toolkit: play, personalization, partnerships
    '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 4l5.5 13.5L44 18l-11 9.5L36.5 42 24 34l-12.5 8L15 27.5 4 18l14.5-.5z"/></svg>',
    '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="19"/><circle cx="24" cy="24" r="11"/><circle cx="24" cy="24" r="3.5"/></svg>',
    '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="17" cy="24" r="12"/><circle cx="31" cy="24" r="12"/></svg>',
]


class Ctx:
    def __init__(self, v, lang, page, c):
        self.v, self.lang, self.page, self.c = v, lang, page, c
        self.ui = c["ui"]
        self.up = "../" if lang == "en" else "../../"  # from page to docs/
        self.assets = self.up + "assets/"

    def href(self, target):
        """'contact' or 'projects#metro' -> relative URL inside the same language."""
        page, _, anchor = target.partition("#")
        page = "index" if page in ("home", "") else page
        url = "./" if page == "index" else f"{page}.html"
        return url + (f"#{anchor}" if anchor else "")

    def other_lang_href(self):
        f = "" if self.page == "index" else f"{self.page}.html"
        return (f"pl/{f}" or "pl/") if self.lang == "en" else (f"../{f}" or "../")

    def img(self, name, alt="", cls="", eager=False, sizes="100vw"):
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return (f'<img class="{cls}" src="{self.assets}img/{name}" alt="{e(alt)}" {load} decoding="async" '
                f'width="1600" height="1067" sizes="{sizes}">')


# ---------------------------------------------------------------- shared chrome

def head(x):
    p = x.c["pages"][PAGE_KEY.get(x.page, x.page)]
    canon_base = CONFIG.get("site_url", "").rstrip("/")
    f = "" if x.page == "index" else f"{x.page}.html"
    alt = ""
    if canon_base:
        en_url = f"{canon_base}/{x.v}/{f}"
        pl_url = f"{canon_base}/{x.v}/pl/{f}"
        alt = (f'<link rel="canonical" href="{en_url if x.lang == "en" else pl_url}">\n'
               f'<link rel="alternate" hreflang="en" href="{en_url}">\n<link rel="alternate" hreflang="pl" href="{pl_url}">\n'
               f'<link rel="alternate" hreflang="x-default" href="{en_url}">\n')
    return f"""<!DOCTYPE html>
<html lang="{x.lang}" class="v-{x.v}" data-ga="{e(CONFIG.get('ga_measurement_id', ''))}" data-variant="{x.v}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(p['title'])}</title>
<meta name="description" content="{e(p['description'])}">
<meta name="theme-color" content="{VARIANTS[x.v]['theme']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Loyartis">
<meta property="og:title" content="{e(p['title'])}">
<meta property="og:description" content="{e(p['description'])}">
<meta property="og:locale" content="{x.c['locale']}">
<meta property="og:image" content="{x.assets}img/hero-shopper.jpg">
{alt}<link rel="icon" href="{x.assets}favicon.ico" sizes="48x48">
<link rel="icon" href="{x.assets}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{x.assets}favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{x.assets}apple-touch-icon.png">
<link rel="manifest" href="{x.assets}site.webmanifest">
<link rel="stylesheet" href="{x.assets}fonts/fonts.css">
<link rel="stylesheet" href="{x.assets}css/base.css">
<link rel="stylesheet" href="{x.assets}css/{x.v}.css">
<script>document.documentElement.classList.add('js')</script>
<script src="{x.assets}js/site.js" defer></script>
</head>
<body class="page-{x.page}">
<a class="skip" href="#main">{e(x.ui['skip'])}</a>
"""


def lang_switch(x, cls="lang"):
    here, there = x.lang, ("pl" if x.lang == "en" else "en")
    self_href = x.href("index") if x.page == "index" else f"{x.page}.html"
    links = {here: f'<a href="{self_href}" aria-current="true" lang="{here}">{here.upper()}</a>',
             there: (f'<a href="{x.other_lang_href()}" hreflang="{there}" lang="{there}" data-lang="{there}" '
                     f'aria-label="{e(x.ui["lang_switch_aria"])}">{there.upper()}</a>')}
    return f'<div class="{cls}">{links["en"]}<span aria-hidden="true">/</span>{links["pl"]}</div>'


def header(x):
    cur = ' aria-current="page"'
    items = "".join(
        f'<li><a href="{x.href(k)}"{cur if PAGE_KEY.get(x.page, x.page) == k else ""}>{e(x.ui["nav_short"][k])}</a></li>'
        for k in NAV)
    return f"""<header class="hdr" data-hdr>
  <div class="hdr__in">
    <a class="brand" href="{x.href('index')}" aria-label="Loyartis – {e(x.ui['nav']['home'])}">{LOGO}</a>
    <nav class="nav" id="site-nav" aria-label="Main">
      <ul>{items}</ul>
      {lang_switch(x, "lang lang--menu")}
    </nav>
    <div class="hdr__tools">
      {lang_switch(x)}
      <a class="btn btn--sm hdr__cta" href="{x.href('contact')}">{e(x.c['home']['closing']['cta'])}</a>
      <button class="burger" type="button" aria-controls="site-nav" aria-expanded="false" data-open="{e(x.ui['menu'])}" data-close="{e(x.ui['close'])}">
        <span class="burger__bars" aria-hidden="true"><span></span><span></span></span><span class="sr">{e(x.ui['menu'])}</span>
      </button>
    </div>
  </div>
</header>
<main id="main">
"""


def footer(x):
    co, ui = x.c["company"], x.ui
    nav = "".join(f'<li><a href="{x.href(k)}">{e(ui["nav"][k])}</a></li>' for k in NAV)
    year = datetime.date.today().year
    return f"""</main>
<footer class="ftr">
  <div class="wrap ftr__top">
    <div class="ftr__brand">
      <a class="brand" href="{x.href('index')}" aria-label="Loyartis">{LOGO}</a>
      <p class="ftr__line">{e(co['tagline'])}</p>
      <p class="ftr__tag">{e(ui['footer_tagline'])}</p>
    </div>
    <div class="ftr__col">
      <h2 class="ftr__h">{e(ui['footer_nav'])}</h2>
      <ul>{nav}</ul>
    </div>
    <div class="ftr__col">
      <h2 class="ftr__h">{e(ui['footer_contact'])}</h2>
      <ul>
        <li>{e(co['name'])}</li>
        <li><a href="mailto:{co['email']}">{e(co['email'])}</a></li>
        <li><a href="tel:{co['phone_href']}">{e(co['phone'])}</a></li>
        <li><a href="{co['linkedin']}" rel="noopener" target="_blank">LinkedIn</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap ftr__bottom">
    <p>© {year} {e(co['name'])}. {e(ui['rights'])}</p>
    <p class="ftr__links"><a href="{x.href('privacy')}">{e(ui['privacy'])}</a>
      <button type="button" class="linkbtn" data-cc-open>{e(ui['cookie_settings'])}</button>
      {lang_switch(x)}</p>
  </div>
</footer>
{cookie_banner(x)}
</body>
</html>
"""


def cookie_banner(x):
    k = x.ui["cookie"]
    return f"""<div class="cc" id="cc" role="dialog" aria-modal="false" aria-labelledby="cc-title" hidden>
  <div class="cc__box">
    <p class="cc__title" id="cc-title">{e(k['title'])}</p>
    <p class="cc__text">{e(k['text'])} <a href="{x.href('privacy')}">{e(k['policy'])}</a></p>
    <form class="cc__prefs" id="cc-prefs" hidden>
      <label class="cc__opt"><input type="checkbox" checked disabled> <span><b>{e(k['necessary'])}</b> {e(k['necessary_desc'])}</span></label>
      <label class="cc__opt"><input type="checkbox" name="analytics" id="cc-analytics"> <span><b>{e(k['analytics'])}</b> {e(k['analytics_desc'])}</span></label>
    </form>
    <div class="cc__btns">
      <button type="button" class="btn btn--ghost btn--sm" data-cc="settings">{e(k['settings'])}</button>
      <button type="button" class="btn btn--ghost btn--sm" data-cc="save" hidden>{e(k['save'])}</button>
      <button type="button" class="btn btn--ghost btn--sm" data-cc="reject">{e(k['reject'])}</button>
      <button type="button" class="btn btn--sm" data-cc="accept">{e(k['accept'])}</button>
    </div>
  </div>
</div>"""


def btn(x, text, target, cls=""):
    return f'<a class="btn {cls}" href="{x.href(target)}"><span>{e(text)}</span>{ARROW}</a>'


def label(text):
    return f'<p class="label">{e(text)}</p>'


# ---------------------------------------------------------------- home sections

def hero_home(x):
    h = x.c["home"]["hero"]
    ctas = f'<div class="ctas">{btn(x, h["cta1"], h["cta1_link"])}{btn(x, h["cta2"], h["cta2_link"], "btn--ghost")}</div>'
    if x.v == "a":
        lines = "".join(f'<span class="hero__line">{e(w)}</span>' for w in h["eyebrow"].split(" "))
        return f"""<section class="hero hero--a">
  <div class="hero__card">
    {x.img('hero-shopper.jpg', '', 'hero__img', eager=True)}
    <div class="hero__shade"></div>
    <div class="hero__inner wrap">
      <p class="hero__display" aria-hidden="true">{lines}</p>
      <div class="hero__copy">
        <h1 class="hero__h">{e(h['headline'])}</h1>
        <p class="hero__sub">{e(h['sub'])}</p>
        {ctas}
      </div>
    </div>
  </div>
</section>"""
    if x.v == "b":
        return f"""<section class="hero hero--b">
  <svg class="hero__arcs" viewBox="0 0 1200 800" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <path d="M-100 700 C 300 200, 900 900, 1300 150"/><path d="M-100 760 C 350 300, 850 950, 1300 260"/><path d="M200 900 C 500 400, 800 500, 1300 -50"/>
  </svg>
  <div class="wrap hero__grid">
    <div class="hero__copy">
      <p class="eyebrow">{e(h['eyebrow'])}</p>
      <h1 class="hero__h">{acc(h['headline'], 2)}</h1>
      <p class="hero__sub">{e(h['sub'])}</p>
      {ctas}
    </div>
    <figure class="hero__fig">{x.img('hero-shopper.jpg', '', 'hero__img', eager=True, sizes="(min-width: 900px) 40vw, 100vw")}</figure>
  </div>
</section>"""
    # c
    return f"""<section class="hero hero--c">
  <div class="wrap">
    <div class="dots" aria-hidden="true"><i></i><i></i><i></i></div>
    <p class="eyebrow">{e(h['eyebrow'])}</p>
    <h1 class="hero__h">{acc(h['headline'], 2)}</h1>
    <div class="hero__foot">
      <p class="hero__sub">{e(h['sub'])}</p>
      {ctas}
    </div>
  </div>
</section>"""


def sec_intro(x):
    s = x.c["home"]["intro"]
    proof = "".join(f'<li class="proof__item reveal"><span class="proof__v">{e(p["value"])}</span>'
                    f'<span class="proof__l">{e(p["label"])}</span></li>' for p in s["proof"])
    strip = "".join(x.img(n, "", "strip__img", sizes="(min-width: 900px) 33vw, 80vw") for n in
                    ("workshop-notes.jpg", "whiteboard.jpg", "sunlit-office.jpg"))
    return f"""<section class="sec sec--intro">
  <div class="wrap">
    {label(x.ui['label_who'])}
    <h2 class="sec__h big">{acc(s['headline'])}</h2>
    <p class="lead" data-lit>{e(s['body'])}</p>
    <ul class="proof">{proof}</ul>
  </div>
  <div class="strip" aria-hidden="true">{strip}</div>
</section>"""


def sec_stats(x):
    s = x.c["home"]["stats"]
    items = "".join(f'<li class="stat reveal"><span class="stat__v">{e(i["value"])}</span>'
                    f'<span class="stat__l">{e(i["label"])}</span><span class="stat__s">{e(x.ui["source"])}: {e(i["source"])}</span></li>'
                    for i in s["items"])
    return f"""<section class="sec sec--stats">
  <div class="wrap">
    <div class="sec__head">{label(x.ui['label_why'])}<h2 class="sec__h">{acc(s['headline'])}</h2><p class="sec__sub">{e(s['sub'])}</p></div>
    <ul class="stats">{items}</ul>
  </div>
</section>"""


def sec_process(x):
    s = x.c["home"]["process"]
    steps = "".join(f'<li class="step reveal"><span class="step__n">0{i + 1}</span><h3 class="step__t">{e(st["title"])}</h3>'
                    f'<p>{e(st["body"])}</p></li>' for i, st in enumerate(s["steps"]))
    return f"""<section class="sec sec--process">
  <div class="wrap">
    <div class="sec__head">{label(x.ui['label_how'])}<h2 class="sec__h">{acc(s['headline'])}</h2><p class="sec__sub">{e(s['sub'])}</p></div>
    <ol class="steps">{steps}</ol>
    <div class="sec__more">{btn(x, s['cta'], s['cta_link'], 'btn--ghost')}</div>
  </div>
</section>"""


def sec_services(x):
    s = x.c["home"]["services"]
    cards = "".join(f'<li class="reveal"><a class="card" href="{x.href(c["link"])}"><span class="card__n">0{i + 1}</span>'
                    f'<h3 class="card__t">{e(c["title"])}</h3><p class="card__b">{e(c["body"])}</p>'
                    f'<span class="card__go" aria-hidden="true">{ARROW}</span></a></li>' for i, c in enumerate(s["cards"]))
    return f"""<section class="sec sec--services">
  <div class="wrap">
    <div class="sec__head">{label(x.ui['label_what'])}<h2 class="sec__h">{acc(s['headline'])}</h2><p class="sec__sub">{e(s['sub'])}</p></div>
    <ul class="cards">{cards}</ul>
    <div class="sec__more">{btn(x, s['cta'], s['cta_link'])}</div>
  </div>
</section>"""


def sec_toolkit(x):
    s = x.c["home"]["toolkit"]
    items = "".join(f'<li class="tool reveal"><span class="tool__i">{ICONS[i]}</span><h3 class="tool__t">{e(t["title"])}</h3>'
                    f'<p>{e(t["body"])}</p></li>' for i, t in enumerate(s["items"]))
    return f"""<section class="sec sec--toolkit">
  <div class="wrap">
    <div class="toolkit__grid">
      <div class="sec__head">{label(x.ui['label_toolkit'])}<h2 class="sec__h">{acc(s['headline'])}</h2><p class="sec__sub">{e(s['sub'])}</p></div>
      <figure class="toolkit__fig">{x.img('family-grocery.jpg', '', 'toolkit__img', sizes="(min-width: 900px) 45vw, 100vw")}</figure>
    </div>
    <ul class="tools">{items}</ul>
  </div>
</section>"""


def sec_logos(x):
    s = x.c["home"]["logos"]
    groups = ""
    for g in s["groups"]:
        names = "".join(f"<li>{e(n)}</li>" for n in g["logos"])
        groups += (f'<div class="logos__g"><h3 class="logos__t">{e(g["title"])}</h3>'
                   f'<div class="marquee"><ul class="marquee__track">{names}</ul>'
                   f'<ul class="marquee__track" aria-hidden="true">{names}</ul></div></div>')
    return f"""<section class="sec sec--logos">
  <div class="wrap">
    <div class="sec__head">{label(x.ui['label_clients'])}<h2 class="sec__h">{acc(s['headline'])}</h2><p class="sec__sub">{e(s['sub'])}</p></div>
  </div>
  {groups}
</section>"""


def sec_featured(x):
    s = x.c["home"]["featured"]
    cards = "".join(f'<li class="reveal"><a class="work" href="{x.href(c["link"])}"><figure class="work__fig">'
                    f'{x.img(c["img"], "", "work__img", sizes="(min-width: 900px) 33vw, 100vw")}</figure>'
                    f'<p class="work__c">{e(c["client"])}</p><h3 class="work__t">{e(c["headline"])}</h3>'
                    f'<p class="work__b">{e(c["body"])}</p><span class="work__go">{e(x.ui["read_more"])} {ARROW}</span></a></li>'
                    for c in s["cards"])
    return f"""<section class="sec sec--work">
  <div class="wrap">
    <div class="sec__head sec__head--row">{label(x.ui['label_work'])}<h2 class="sec__h">{acc(s['headline'])}</h2>{btn(x, s['cta'], s['cta_link'], 'btn--ghost')}</div>
    <ul class="works">{cards}</ul>
  </div>
</section>"""


def sec_closing(x, s):
    body = f'<p class="cta__b">{e(s["body"])}</p>' if s.get("body") else ""
    return f"""<section class="sec sec--cta">
  <div class="wrap cta">
    <h2 class="cta__h">{acc(s['headline'])}</h2>
    {body}
    {btn(x, s['cta'], s.get('cta_link', 'contact'), 'btn--lg')}
  </div>
</section>"""


def page_hero(x, h, key):
    img = PAGE_IMG.get(key)
    fig = f'<figure class="phero__fig">{x.img(img, "", "phero__img", eager=True)}</figure>' if img else ""
    return f"""<section class="phero{' phero--img' if img else ''}">
  <div class="wrap">
    {label(x.ui['nav'][key] if key in x.ui['nav'] else '')}
    <h1 class="phero__h">{acc(h['headline'])}</h1>
    <p class="phero__sub">{e(h['sub'])}</p>
  </div>
  {fig}
</section>"""


# ---------------------------------------------------------------- pages

def p_index(x):
    c = x.c["home"]
    return "".join([hero_home(x), sec_intro(x), sec_stats(x), sec_process(x), sec_services(x),
                    sec_toolkit(x), sec_logos(x), sec_featured(x), sec_closing(x, c["closing"])])


def p_services(x):
    s = x.c["services"]
    jump = "".join(f'<li><a href="#{i["id"]}">{e(i["title"])}</a></li>' for i in s["items"])
    items = ""
    for n, i in enumerate(s["items"]):
        lst = ""
        if i["list"]:
            lst = (f'<div class="svc__list"><h4>{e(i["list_title"])}</h4><ul>' +
                   "".join(f"<li>{e(li)}</li>" for li in i["list"]) + "</ul></div>")
        items += f"""<article class="svc reveal" id="{i['id']}">
      <div class="svc__meta"><span class="svc__n">0{n + 1}</span><p class="svc__title">{e(i['title'])}</p></div>
      <div class="svc__body">
        <h2 class="svc__h">{e(i['headline'])}</h2>
        <p>{e(i['body'])}</p>
        {lst}
        {btn(x, i['cta'], 'contact', 'btn--ghost')}
      </div>
    </article>"""
    return page_hero(x, s["hero"], "services") + f"""<section class="sec sec--svc">
  <div class="wrap">
    <nav class="jump" aria-label="{e(x.ui['label_services'])}"><ul>{jump}</ul></nav>
    <div class="svcs">{items}</div>
  </div>
</section>""" + sec_closing(x, s["closing"])


def p_approach(x):
    s = x.c["approach"]
    pr = "".join(f'<li class="principle reveal"><span class="principle__n">0{i + 1}</span><div><h3>{e(p["title"])}</h3>'
                 f'<p>{e(p["body"])}</p></div></li>' for i, p in enumerate(s["principles"]["items"]))
    pc = "".join(f'<li class="tool reveal"><h3 class="tool__t">{e(p["title"])}</h3><p>{e(p["body"])}</p></li>'
                 for p in s["practice"]["items"])
    return page_hero(x, s["hero"], "approach") + f"""<section class="sec sec--principles">
  <div class="wrap">
    <div class="sec__head">{label(x.ui['label_principles'])}<h2 class="sec__h">{acc(s['principles']['headline'])}</h2></div>
    <ol class="principles">{pr}</ol>
  </div>
</section>
<section class="sec sec--practice">
  <div class="wrap">
    <div class="sec__head">{label(x.ui['label_practice'])}<h2 class="sec__h">{acc(s['practice']['headline'])}</h2></div>
    <ul class="tools tools--4">{pc}</ul>
  </div>
</section>""" + sec_closing(x, s["closing"])


def p_about(x):
    s = x.c["about"]
    people = ""
    for p in s["team"]["people"]:
        initials = "".join(w[0] for w in p["name"].split()[:2])
        li = (f'<a class="btn btn--ghost btn--sm" href="{e(p["linkedin"])}" rel="noopener" target="_blank">LinkedIn {ARROW}</a>'
              if p.get("linkedin") else "")
        people += f"""<article class="person reveal">
      <div class="person__mono" aria-hidden="true">{e(initials)}</div>
      <div><h3 class="person__n">{e(p['name'])}</h3><p class="person__r">{e(p['role'])}</p>
      <p class="person__b">{e(p['body'])}</p>{li}</div>
    </article>"""
    why = "".join(f'<li class="principle reveal"><span class="principle__n">0{i + 1}</span><div><h3>{e(r["title"])}</h3>'
                  f'<p>{e(r["body"])}</p></div></li>' for i, r in enumerate(s["why"]["items"]))
    return page_hero(x, s["hero"], "about") + f"""<section class="sec sec--story">
  <div class="wrap">
    {label(x.ui['label_story'])}
    <p class="quote" data-lit>{e(s['story']['body'])}</p>
  </div>
</section>
<section class="sec sec--team">
  <div class="wrap">
    <div class="sec__head"><h2 class="sec__h">{e(s['team']['headline'])}</h2></div>
    {people}
  </div>
</section>
<section class="sec sec--principles">
  <div class="wrap">
    <div class="sec__head">{label(x.ui['label_reasons'])}<h2 class="sec__h">{acc(s['why']['headline'])}</h2></div>
    <ol class="principles">{why}</ol>
  </div>
</section>""" + sec_closing(x, s["closing"])


def p_projects(x):
    s = x.c["projects"]
    cases = ""
    for i, cs in enumerate(s["cases"]):
        ch = "".join(f"<li>{e(t)}</li>" for t in cs["challenge"])
        did = "".join(f"<li>{e(t)}</li>" for t in cs["did"])
        out = (f'<div class="case__out"><h3>{e(x.ui["outcome"])}</h3><p>{e(cs["outcome"])}</p></div>' if cs["outcome"] else "")
        res = ""
        if cs["results"]:
            res = (f'<div class="case__res"><h3>{e(x.ui["results"])}</h3><ul class="stats stats--case">' +
                   "".join(f'<li class="stat"><span class="stat__v">{e(r["value"])}</span><span class="stat__l">{e(r["label"])}</span></li>'
                           for r in cs["results"]) + "</ul></div>")
        cases += f"""<article class="case reveal" id="{cs['id']}">
      <header class="case__head">
        <p class="case__client">0{i + 1} — {e(cs['client_name'])}</p>
        <h2 class="case__h">{e(cs['title'])}</h2>
        <p class="case__about"><b>{e(x.ui['client'])}:</b> {e(cs['client'])}</p>
      </header>
      <figure class="case__fig">{x.img(cs['img'], '', 'case__img')}</figure>
      <div class="case__cols">
        <div><h3>{e(x.ui['challenge'])}</h3><ul class="ticks">{ch}</ul></div>
        <div><h3>{e(x.ui['what_we_did'])}</h3><ul class="ticks">{did}</ul></div>
      </div>
      {out}{res}
    </article>"""
    return page_hero(x, s["hero"], "projects") + f"""<section class="sec sec--cases">
  <div class="wrap">{cases}</div>
</section>""" + sec_closing(x, s["closing"])


def p_contact(x):
    s, co, ui = x.c["contact"], x.c["company"], x.ui
    f = s["form"]
    opts = "".join(f"<option>{e(o)}</option>" for o in f["topics"])
    req = f'<span class="req" aria-hidden="true">*</span>'
    return page_hero(x, s["hero"], "contact") + f"""<section class="sec sec--contact">
  <div class="wrap contact">
    <form class="form" id="contact-form" novalidate data-to="{co['email']}" data-subject="{e(f['subject'])}">
      <div class="form__row">
        <label class="field"><span>{e(f['name'])} {req}</span><input name="name" autocomplete="name" required></label>
        <label class="field"><span>{e(f['company'])}</span><input name="company" autocomplete="organization"></label>
      </div>
      <div class="form__row">
        <label class="field"><span>{e(f['email'])} {req}</span><input name="email" type="email" autocomplete="email" required></label>
        <label class="field"><span>{e(f['phone'])}</span><input name="phone" type="tel" autocomplete="tel"></label>
      </div>
      <label class="field"><span>{e(f['topic'])}</span><select name="topic"><option value="">{e(f['topic_placeholder'])}</option>{opts}</select></label>
      <label class="field"><span>{e(f['message'])} {req}</span><textarea name="message" rows="6" required></textarea></label>
      <p class="form__note">{e(ui['form_mail_note'])}</p>
      <button class="btn btn--lg" type="submit"><span>{e(f['submit'])}</span>{ARROW}</button>
      <p class="form__thanks" role="status" hidden>{e(f['thanks'])}</p>
    </form>
    <aside class="contact__details">
      <h2 class="ftr__h">{e(s['details']['headline'])}</h2>
      <dl>
        <dt>{e(s['details']['email_label'])}</dt><dd><a href="mailto:{co['email']}">{e(co['email'])}</a></dd>
        <dt>{e(s['details']['phone_label'])}</dt><dd><a href="tel:{co['phone_href']}">{e(co['phone'])}</a></dd>
        <dt>{e(s['details']['linkedin_label'])}</dt><dd><a href="{co['linkedin']}" rel="noopener" target="_blank">{e(s['details']['linkedin_text'])}</a></dd>
      </dl>
      <p class="contact__line">{e(co['tagline'])}</p>
    </aside>
  </div>
</section>"""


def p_privacy(x):
    s = x.c["privacy"]
    secs = "".join(f"<h2>{e(p['title'])}</h2><p>{e(p['body'])}</p>" for p in s["sections"])
    return f"""<section class="phero">
  <div class="wrap"><h1 class="phero__h">{e(s['headline'])}</h1><p class="phero__sub note">{e(s['draft_note'])}</p></div>
</section>
<section class="sec sec--prose"><div class="wrap prose">{secs}
<p><button type="button" class="btn btn--ghost" data-cc-open>{e(x.ui['cookie_settings'])}</button></p></div></section>"""


RENDER = {"index": p_index, "services": p_services, "approach": p_approach, "about": p_about,
          "projects": p_projects, "contact": p_contact, "privacy": p_privacy}


def chooser():
    cards = ""
    for k, v in VARIANTS.items():
        cards += f"""<li class="choice choice--{k}">
      <a class="choice__main" href="{k}/"><span class="choice__k">{e(v['name'])}</span><span class="choice__l">{e(v['label'])}</span>
      <span class="choice__d">{e(v['desc'])}</span></a>
      <p class="choice__langs"><a href="{k}/">English</a> · <a href="{k}/pl/">Polski</a></p>
    </li>"""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Loyartis – website design variants</title><meta name="robots" content="noindex">
<link rel="icon" href="assets/favicon.ico" sizes="48x48"><link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="stylesheet" href="assets/fonts/fonts.css"><link rel="stylesheet" href="assets/css/chooser.css"></head>
<body><main class="chooser">{LOGO}
<h1>Website design variants</h1>
<p>Three designs built on the same English and Polish content. Open each one, try it on your phone, and pick the one to take forward.</p>
<ul class="choices">{cards}</ul></main></body></html>
"""


def manifest():
    return json.dumps({"name": "Loyartis", "short_name": "Loyartis", "icons": [
        {"src": "favicon-32.png", "sizes": "32x32", "type": "image/png"},
        {"src": "apple-touch-icon.png", "sizes": "180x180", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}],
        "theme_color": "#ffffff", "background_color": "#ffffff", "display": "browser"}, indent=2)


def main():
    # overwrite in place (deleting the folder fails on synced drives such as Google Drive / OneDrive)
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    (OUT / "assets" / "site.webmanifest").write_text(manifest(), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    content = {l: json.loads((ROOT / "content" / f"{l}.json").read_text(encoding="utf-8")) for l in LANGS}
    n = 0
    for v in VARIANTS:
        for lang in LANGS:
            d = OUT / v / ("" if lang == "en" else lang)
            d.mkdir(parents=True, exist_ok=True)
            for page in PAGES:
                x = Ctx(v, lang, page, content[lang])
                (d / f"{page}.html").write_text(head(x) + header(x) + RENDER[page](x) + footer(x), encoding="utf-8")
                n += 1
    (OUT / "index.html").write_text(chooser(), encoding="utf-8")
    print(f"built {n} pages into {OUT}")


if __name__ == "__main__":
    main()
