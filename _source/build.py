#!/usr/bin/env python3
"""Static generator for the six-language site.

Reads the dictionaries in _source/i18n/*.py (identical key sets, validated here)
and writes pre-rendered, crawlable HTML for every language, plus sitemap.xml,
robots.txt, llms.txt and 404.html. Run:  python3 _source/build.py

Jekyll (GitHub Pages) ignores folders starting with an underscore, so _source/
is not published.
"""
import html, json, importlib.util, sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://omar-osama-ali.github.io/ElSayed-Ellakka/"
CODES = ["en", "ar", "zh", "ko", "fr", "ur"]
LASTMOD = "2026-11-29"
VER = "20261129"
PHONE_TEL, PHONE_TXT, EMAIL = "+201001465703", "+20 100 146 5703", "elakka.seniorconsultant@gmail.com"
WA_BASE = "https://wa.me/201001465703"
LINKEDIN = "https://www.linkedin.com/in/sayed-elakka-4b165b25b/"
CREDIT_URL = "https://omar-osama-ali.github.io/ElSayed-Ellakka/"

# Google Fonts per language. Latin faces come first in every stack so the Latin name and
# numerals keep the brand typography; native scripts get a face designed for that script.
LATIN = "family=Cormorant+Garamond:wght@500;600;700&family=Source+Sans+3:wght@400;500;600;700"
FONTS = {
    "en": LATIN, "fr": LATIN,
    "ar": LATIN + "&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Noto+Naskh+Arabic:wght@500;600;700",
    "ur": LATIN + "&family=Noto+Nastaliq+Urdu:wght@400;500;600;700&family=Noto+Naskh+Arabic:wght@400;500;600;700",
    "zh": LATIN + "&family=Noto+Serif+SC:wght@500;600;700&family=Noto+Sans+SC:wght@400;500;700",
    "ko": LATIN + "&family=Noto+Serif+KR:wght@500;600;700&family=Noto+Sans+KR:wght@400;500;700",
}
HTML_LANG = {"en": "en", "ar": "ar", "zh": "zh-Hans", "ko": "ko", "fr": "fr", "ur": "ur"}


def load(code):
    spec = importlib.util.spec_from_file_location(code, ROOT / "_source" / "i18n" / f"{code}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.T


DICT = {c: load(c) for c in CODES}
EN = DICT["en"]
bad = False
for c in CODES[1:]:
    miss, extra = set(EN) - set(DICT[c]), set(DICT[c]) - set(EN)
    if miss or extra:
        bad = True
        print(f"[{c}] missing: {sorted(miss)} extra: {sorted(extra)}")
    for k, v in DICT[c].items():
        if not isinstance(v, str) or (not v.strip() and not k.endswith("_b")):
            print(f"[{c}] empty value: {k}"); bad = True
if bad:
    sys.exit("Dictionary validation failed")


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def page_url(code):
    return BASE if code == "en" else f"{BASE}{code}/"


def legal_url(code, name):
    return f"{BASE}{name}.html" if code == "en" else f"{BASE}{code}/{name}.html"


def rel(code, target, name=""):
    """Relative link from a page in `code`'s folder to `target`'s page (or legal page `name`)."""
    root = "" if code == "en" else "../"
    folder = "" if target == "en" else f"{target}/"
    return f"{root}{folder}{name}" if name else f"{root}{folder}"


def ltr(s):
    return f'<span class="ltr">{esc(s)}</span>'


SVG = {
    "wa": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><use href="#wa"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5A7 7 0 005 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    "sun": '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "moon": '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "up": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg>',
    "x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    "prev": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>',
    "next": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>',
}
SVG["globe"] = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
                '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.6 2.6 3.9 5.6 3.9 9s-1.3 6.4-3.9 9c-2.6-2.6-3.9-5.6-3.9-9S9.4 5.6 12 3z"/></svg>')
WA_SYMBOL = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><symbol id="wa" viewBox="0 0 24 24"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.3-.15-1.263-.465-2.403-1.485-.888-.795-1.484-1.77-1.66-2.07-.174-.3-.019-.465.13-.615.136-.135.301-.345.451-.52.146-.181.194-.301.297-.496.1-.21.049-.375-.025-.524-.075-.15-.672-1.62-.922-2.206-.24-.584-.487-.51-.672-.51-.172-.015-.371-.015-.571-.015-.2 0-.523.074-.797.359-.273.3-1.045 1.02-1.045 2.475s1.07 2.865 1.219 3.075c.149.18 2.095 3.195 5.076 4.483.709.307 1.262.49 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.414-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></symbol></defs></svg>')


class Page:
    def __init__(self, code):
        self.c, self.T = code, DICT[code]
        self.R = "" if code == "en" else "../"
        self.rtl = self.T["dir"] == "rtl"
        self.wa = f"{WA_BASE}?text={quote(self.T['wa_prefill'], safe='')}"

    def t(self, k):
        return esc(self.T[k])

    def a(self, k):
        return attr(self.T[k])

    # ---------------------------------------------------------------- head
    def alternates(self, legal=""):
        out = []
        for c in CODES:
            u = legal_url(c, legal) if legal else page_url(c)
            out.append(f'<link rel="alternate" hreflang="{c}" href="{u}">')
        u = legal_url("en", legal) if legal else page_url("en")
        out.append(f'<link rel="alternate" hreflang="x-default" href="{u}">')
        return "\n".join(out)

    def head(self, title, desc, canonical, legal="", home=True):
        T, c, R = self.T, self.c, self.R
        og_title = title
        locales = "\n".join(f'<meta property="og:locale:alternate" content="{DICT[o]["og_locale"]}">' for o in CODES if o != c)
        redirect = ""
        if c == "en" and home:
            targets = json.dumps({o: rel("en", o) for o in CODES if o != "en"})
            redirect = ("try{var s=localStorage.getItem('ee-lang'),m=" + targets +
                        ";if(s&&m[s])location.replace(m[s]+location.hash)}catch(e){}")
        ld = ""
        if home:
            ld = json.dumps({
                "@context": "https://schema.org",
                "@graph": [
                    {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": "Elsayed Ellakka", "inLanguage": c},
                    {"@type": "WebPage", "@id": canonical + "#webpage", "url": canonical, "name": title,
                     "description": desc, "inLanguage": c, "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#person"}},
                    {"@type": "Person", "@id": BASE + "#person", "name": "Elsayed Ellakka", "honorificPrefix": T["rank"],
                     "jobTitle": T["job"], "description": T["meta.ld_desc"], "url": BASE,
                     "image": BASE + "assets/img/portrait.webp", "nationality": {"@type": "Country", "name": "Egypt"},
                     "address": {"@type": "PostalAddress", "addressLocality": "Cairo", "addressCountry": "EG"},
                     "email": "mailto:" + EMAIL, "telephone": PHONE_TEL, "sameAs": [LINKEDIN]},
                ]}, ensure_ascii=False, indent=2)
            ld = f'<script type="application/ld+json">\n{ld}\n</script>'
        return f"""<!doctype html>
<html lang="{HTML_LANG[c]}" dir="{T['dir']}" data-lang="{c}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{attr(desc)}">
<meta name="author" content="Elsayed Ellakka">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#142536">
<link rel="canonical" href="{canonical}">
{self.alternates(legal)}
<link rel="icon" href="{R}favicon.svg" type="image/svg+xml">
<link rel="alternate icon" href="{R}favicon.ico" sizes="any">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Elsayed Ellakka">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{attr(og_title)}">
<meta property="og:description" content="{attr(T['meta.og_desc'] if home else desc)}">
<meta property="og:locale" content="{T['og_locale']}">
{locales}
<meta property="og:image" content="{BASE}assets/img/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{attr(T['meta.og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{attr(T['meta.tw_title'] if home else title)}">
<meta name="twitter:description" content="{attr(T['meta.og_desc'] if home else desc)}">
<meta name="twitter:image" content="{BASE}assets/img/og-image.jpg">
<script>
{redirect}
var d=document.documentElement;d.className='js'+(innerWidth<1360?' compact':'');
try{{var t=localStorage.getItem('theme');if(t)d.setAttribute('data-theme',t)}}catch(e){{}}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{FONTS[c]}&amp;display=swap">
<link rel="stylesheet" href="{R}css/styles.css?v={VER}">
{ld}
</head>"""

    # ---------------------------------------------------------------- header
    def switcher(self):
        T, c = self.T, self.c
        items = []
        for o in CODES:
            cur = ' aria-current="true"' if o == c else ""
            items.append(f'<li><a href="{rel(c, o)}" lang="{HTML_LANG[o]}" hreflang="{o}" data-lang="{o}"{cur}>{esc(DICT[o]["native"])}</a></li>')
        return f"""<li class="lang-li">
          <details class="lang" id="lang">
            <summary aria-label="{attr(T['a11y.lang'])}: {attr(T['native'])}">{SVG['globe']}<span class="lang-cur">{esc(T['native'])}</span><span class="chev-s" aria-hidden="true"></span></summary>
            <ul class="lang-list">{''.join(items)}</ul>
          </details>
        </li>"""

    def header(self):
        T = self.T
        navs = [("home", "nav.home"), ("about", "nav.about"), ("experience", "nav.experience"), ("services", "nav.services"),
                ("industries", "nav.industries"), ("international", "nav.international"), ("engagements", "nav.engagements"),
                ("gallery", "nav.gallery"), ("contact", "nav.contact")]
        lis = []
        for i, k in navs:
            hid = " data-gallery hidden" if i == "gallery" else ""
            lis.append(f'<li{hid}><a href="#{i}">{self.t(k)}</a></li>')
        return f"""<a class="skip" href="#main">{self.t('a11y.skip')}</a>

<header class="site">
  <div class="wrap nav">
    <a class="brand" href="#home" aria-label="{self.a('a11y.home')}"><b>ELSAYED ELLAKKA</b><span>{self.t('rank')}</span></a>
    <nav aria-label="{self.a('a11y.nav_primary')}">
      <ul class="menu" id="menu">
        {''.join(lis)}
        {self.switcher()}
      </ul>
    </nav>
    <div class="tools">
      <a aria-label="{self.a('a11y.wa')}" class="btn btn-wa nav-cta" href="{self.wa}" target="_blank" rel="noopener noreferrer">{SVG['wa']}<span>{self.t('nav.whatsapp')}</span></a>
      <button class="icon-btn" id="theme" type="button" aria-label="{self.a('a11y.theme')}">{SVG['sun']}{SVG['moon']}</button>
      <button class="icon-btn burger" id="burger" type="button" aria-label="{self.a('a11y.menu_open')}" aria-expanded="false" aria-controls="menu">{SVG['menu']}</button>
    </div>
  </div>
</header>"""

    # ---------------------------------------------------------------- sections
    def hero(self):
        return f"""<section class="hero" id="home" aria-labelledby="hero-title">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">{self.t('hero.eyebrow')}</p>
      <h1 id="hero-title">ELSAYED ELLAKKA</h1>
      <p class="rank">{self.t('rank')}</p>
      <p class="designation">{self.t('job')}</p>
      <p class="loc">{SVG['pin']}{self.t('hero.loc')}</p>
      <p class="tagline">{self.t('tagline')}</p>
      <div class="cta-row">
        <a class="btn btn-primary" href="#contact">{self.t('hero.cta_primary')}</a>
        <a class="btn btn-wa" href="{self.wa}" target="_blank" rel="noopener noreferrer">{SVG['wa']}{self.t('hero.cta_wa')}</a>
      </div>
      <p class="hero-links">
        <a class="link" href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">{self.t('hero.linkedin')}</a>
        <a class="link" href="#experience">{self.t('hero.explore')}</a>
      </p>
    </div>
    <figure class="portrait">
      <img src="{self.R}assets/img/portrait.webp" width="900" height="1238" alt="{self.a('hero.alt')}" fetchpriority="high" decoding="async">
      <figcaption>{self.t('hero.caption')}</figcaption>
    </figure>
  </div>
</section>"""

    def about(self):
        T = self.T
        facts = "".join(f'<li><span>{self.t(f"about.f{i}k")}</span><span>{self.t(f"about.f{i}v")}</span></li>' for i in range(1, 5))
        blocks = []
        for i in range(1, 6):
            if i == 4:
                p = f'{self.t("about.b4.pa")}<a class="link" href="#international">{self.t("about.b4.link")}</a>{self.t("about.b4.pb")}'
            else:
                p = self.t(f"about.b{i}.p")
            blocks.append(f'<div><h3><span class="num">{i:02d}</span>{self.t(f"about.b{i}.t")}</h3><p>{p}</p></div>')
        return f"""<section class="alt" id="about" aria-labelledby="about-t">
  <div class="wrap two">
    <aside class="about-side">
      <p class="eyebrow">{self.t('about.eyebrow')}</p>
      <h2 id="about-t">{self.t('about.h2')}</h2>
      <ul class="facts">{facts}</ul>
    </aside>
    <div class="about-blocks">{''.join(blocks)}</div>
  </div>
</section>"""

    def who(self):
        links = {1: 1, 2: 2, 3: 1, 4: 3, 5: 4}  # audience -> related service
        lis = []
        for i in range(1, 6):
            s = links[i]
            lis.append(f'<li><span class="num a-n">{i:02d}</span><div><h3>{self.t(f"who.{i}.t")}</h3><p>{self.t(f"who.{i}.d")}</p></div>'
                       f'<a class="link" href="#s{s}" data-open-svc="s{s}">{self.t(f"svc.{s}.t")}</a></li>')
        return f"""<section id="who" aria-labelledby="who-t">
  <div class="wrap">
    <div class="head"><p class="eyebrow">{self.t('who.eyebrow')}</p><h2 id="who-t">{self.t('who.h2')}</h2></div>
    <ol class="aud">{''.join(lis)}</ol>
  </div>
</section>"""

    def accordion(self, idp, n, title, sub, body, h="h3", is_open=False):
        opened = "true" if is_open else "false"
        return (f'<article class="exp-item" data-open="{opened}"><{h} class="acc-h"><button type="button" aria-expanded="{opened}" aria-controls="{idp}{n}">'
                f'<span class="exp-no num">{n:02d}</span><span class="exp-t">{title}{sub}</span><span class="chev" aria-hidden="true"></span></button></{h}>'
                f'<div class="exp-body" id="{idp}{n}"><div>{body}</div></div></article>')

    def services(self):
        items = []
        for n in range(1, 6):
            bl = "".join(f'<li>{self.t(f"svc.{n}.b{j}")}</li>' for j in range(1, 5))
            items.append(self.accordion("s", n, self.t(f"svc.{n}.t"), "", f'<p>{self.t(f"svc.{n}.d")}</p><ul>{bl}</ul>', "h3", n == 1))
        return f"""<section class="alt" id="services" aria-labelledby="sv-t">
  <div class="wrap two">
    <div class="about-side">
      <p class="eyebrow">{self.t('svc.eyebrow')}</p>
      <h2 id="sv-t">{self.t('svc.h2')}</h2>
      <p class="lede">{self.t('svc.lede')}</p>
    </div>
    <div class="exp">{''.join(items)}</div>
  </div>
</section>"""

    def experience(self):
        cb = "".join(f'<li>{self.t(f"exp.c.b{j}")}</li>' for j in range(1, 7))
        cur = self.accordion("e", 1, self.t("exp.c.t"), f'<small>{self.t("exp.c.s")}</small>',
                             f'<span class="tag">{self.t("exp.tag_cur")}</span><p>{self.t("exp.c.d")}</p><ul>{cb}</ul>', "h4", True)
        prev = []
        for n in range(1, 5):
            body = f'<span class="tag">{self.t("exp.tag_prev")}</span><p>{self.t(f"exp.p{n}.d")}</p><p class="period">{self.t("exp.period")}</p>'
            a = self.accordion("e", n + 1, self.t(f"exp.p{n}.t"), f'<small>{self.t(f"exp.p{n}.s")}</small>', body, "h4")
            # number inside the previous list restarts at 01
            a = a.replace(f'<span class="exp-no num">{n + 1:02d}</span>', f'<span class="exp-no num">{n:02d}</span>', 1)
            prev.append(a)
        return f"""<section id="experience" aria-labelledby="exp-t">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">{self.t('exp.eyebrow')}</p>
      <h2 id="exp-t">{self.t('exp.h2')}</h2>
      <p class="note">{self.t('exp.note')}</p>
    </div>
    <h3 class="grp">{self.t('exp.cur')}</h3>
    <div class="exp">{cur}</div>
    <h3 class="grp">{self.t('exp.prev')}</h3>
    <div class="exp">{''.join(prev)}</div>
  </div>
</section>"""

    def education(self):
        return f"""<section class="alt" id="education" aria-labelledby="edu-t">
  <div class="wrap">
    <div class="head"><h2 id="edu-t">{self.t('edu.h')}</h2></div>
    <div class="edu">
      <div><h3>{self.t('edu.1.t')}</h3><p>{self.t('edu.1.d')}</p></div>
      <div><h3>{self.t('edu.2.t')}</h3><p>{self.t('edu.2.d')}</p></div>
    </div>
  </div>
</section>"""

    def industries(self):
        lis = "".join(f'<li><span class="num">{i:02d}</span>{self.t(f"ind.{i}")}</li>' for i in range(1, 7))
        return f"""<section id="industries" aria-labelledby="in2-t">
  <div class="wrap two">
    <div class="about-side"><p class="eyebrow">{self.t('ind.eyebrow')}</p><h2 id="in2-t">{self.t('ind.h2')}</h2></div>
    <ul class="sectors">{lis}</ul>
  </div>
</section>"""

    REGIONS = [
        ("egypt", ["d.home"]), ("bangladesh", ["d.intl_coop", "d.bizdev"]), ("china", ["d.ind_part", "d.eng_coop"]),
        ("south-korea", ["d.tech", "d.ind_coop"]), ("south-africa", ["d.bizdev", "d.infra"]), ("botswana", ["d.bizdev", "d.infra"]),
        ("middle-east", ["d.def", "d.com", "d.rel"]), ("gulf", ["d.more"]), ("europe", ["d.more"]), ("east-africa", ["d.more"]),
    ]
    PINS = {"europe": (380, 80), "middle-east": (450, 124), "gulf": (462, 130), "east-africa": (436, 174), "botswana": (408, 224),
            "south-africa": (410, 238), "bangladesh": (540, 132), "china": (570, 110), "south-korea": (615, 107), "egypt": (420, 126)}
    LABELS = {"europe": (389, 83, "start"), "egypt": (406, 129, "end"), "middle-east": (468, 119, "start"), "gulf": (468, 148, "start"),
              "east-africa": (446, 177, "start"), "botswana": (418, 227, "start"), "south-africa": (420, 241, "start"),
              "bangladesh": (546, 163, "middle"), "china": (570, 98, "middle"), "south-korea": (642, 128, "end")}

    def international(self):
        T = self.T
        names = T["sep"].join(T[f"r.{r}.n"] for r, _ in self.REGIONS)
        pins = []
        for r, _ in self.REGIONS:
            x, y = self.PINS[r]
            if r == "egypt":
                pins.append(f'<circle class="home" cx="{x}" cy="{y}" r="8"/>')
            pins.append(f'<circle class="pin" data-r="{r}" cx="{x}" cy="{y}" r="3.5"/>')
        labels = "".join(f'<text x="{x}" y="{y}" text-anchor="{an}">{self.t(f"r.{r}.n")}</text>' for r, (x, y, an) in self.LABELS.items())
        regs = []
        for r, ds in self.REGIONS:
            tag = f'<span class="home-tag">{self.t("int.home")}</span>' if r == "egypt" else ""
            det = "".join(f"<li>{self.t(d)}</li>" for d in ds)
            regs.append(f'<li data-r="{r}"><button type="button" aria-expanded="false"><span>{self.t(f"r.{r}.n")}{tag}</span><span class="chev" aria-hidden="true"></span></button>'
                        f'<div class="more"><div><ul>{det}</ul></div></div></li>')
        grid_h = "M0 60H720M0 100H720M0 140H720M0 180H720M0 220H720M0 260H720"
        grid_v = "M60 40V290M120 40V290M180 40V290M240 40V290M300 40V290M360 40V290M420 40V290M480 40V290M540 40V290M600 40V290M660 40V290"
        return f"""<section class="deep" id="international" aria-labelledby="int-t">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">{self.t('int.eyebrow')}</p>
      <h2 id="int-t">{self.t('int.h2')}</h2>
      <p class="lede">{self.t('int.lede')}</p>
    </div>
    <div class="intl">
      <svg class="map" id="map" viewBox="320 60 330 205" role="img" aria-label="{attr(T['int.map'])} {attr(names)}">
        <g stroke="#2c4157" stroke-width=".6" fill="none"><path d="{grid_h}"/><path d="{grid_v}"/></g>
        <g id="pins">{''.join(pins)}</g>
        <g aria-hidden="true">{labels}</g>
      </svg>
      <ul class="regions" id="regions">{''.join(regs)}</ul>
    </div>
  </div>
</section>"""

    def engagements(self):
        lis = "".join(f'<li><span class="num">{i:02d}</span><h3>{self.t(f"eng.{i}.t")}</h3><p>{self.t(f"eng.{i}.d")}</p></li>' for i in range(1, 7))
        return f"""<section id="engagements" aria-labelledby="eg-t">
  <div class="wrap two">
    <div class="about-side">
      <p class="eyebrow">{self.t('eng.eyebrow')}</p>
      <h2 id="eg-t">{self.t('eng.h2')}</h2>
      <p class="note">{self.t('eng.note')}</p>
    </div>
    <ol class="eng">{lis}</ol>
  </div>
</section>"""

    def gallery(self):
        return f"""<section class="alt" id="gallery" aria-labelledby="g-t" hidden>
  <div class="wrap">
    <div class="head"><p class="eyebrow">{self.t('gal.eyebrow')}</p><h2 id="g-t">{self.t('gal.h2')}</h2></div>
    <div class="filters" id="filters" role="group" aria-label="{self.a('a11y.filters')}" hidden></div>
    <div class="grid" id="grid"></div>
  </div>
</section>"""

    def contact(self):
        T = self.T
        opts = "".join(f'<option value="{attr(EN[k])}">{self.t(k)}</option>' for k in ("f.o1", "f.o2", "f.o3", "f.o4", "f.o5"))
        return f"""<section class="deep" id="contact" aria-labelledby="c-t">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">{self.t('ct.eyebrow')}</p>
      <h2 id="c-t">{self.t('ct.h2')}</h2>
      <p class="lede">{self.t('ct.lede')}</p>
    </div>
    <div class="contact-split">
      <div>
        <div class="big-wa">
          <a class="btn btn-wa" href="{self.wa}" target="_blank" rel="noopener noreferrer">{SVG['wa']}{self.t('ct.wa')}</a>
          <a class="btn btn-ghost" href="tel:{PHONE_TEL}">{self.t('ct.call')}&nbsp;{ltr(PHONE_TXT)}</a>
          <a class="btn btn-ghost" href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">{self.t('ct.linkedin')}</a>
        </div>
        <div class="contact-grid one">
          <div class="c-card"><span class="k">{self.t('ct.k_phone')}</span><a class="v tel" href="tel:{PHONE_TEL}">{ltr(PHONE_TXT)}</a><div class="row"><button class="btn btn-ghost copy" type="button" data-copy="{PHONE_TEL}">{self.t('ct.copy_num')}</button></div></div>
          <div class="c-card"><span class="k">{self.t('ct.k_email')}</span><a class="v" href="mailto:{EMAIL}">{ltr(EMAIL)}</a><div class="row"><a class="btn btn-ghost" href="mailto:{EMAIL}">{self.t('ct.write')}</a><button class="btn btn-ghost copy" type="button" data-copy="{EMAIL}">{self.t('ct.copy_addr')}</button></div></div>
          <div class="c-card"><span class="k">{self.t('ct.k_loc')}</span><span class="v">{self.t('ct.loc')}</span></div>
        </div>
      </div>
      <form class="inq" id="inq" novalidate aria-labelledby="inq-t">
        <h3 id="inq-t">{self.t('f.h')}</h3>
        <p class="inq-note">{self.t('f.note')}</p>
        <div class="f"><label for="f-name">{self.t('f.name')}</label><input id="f-name" name="name" autocomplete="name" dir="auto" required><span class="err" id="e-name" role="alert"></span></div>
        <div class="f"><label for="f-org">{self.t('f.org')}</label><input id="f-org" name="org" autocomplete="organization" dir="auto"></div>
        <div class="f"><label for="f-mail">{self.t('f.email')}</label><input id="f-mail" name="email" type="email" autocomplete="email" dir="ltr" required><span class="err" id="e-mail" role="alert"></span></div>
        <div class="f"><label for="f-country">{self.t('f.country')}</label><input id="f-country" name="country" autocomplete="country-name" dir="auto"></div>
        <div class="f"><label for="f-type">{self.t('f.type')}</label>
          <select id="f-type" name="type" required><option value="">{self.t('f.type_ph')}</option>{opts}</select><span class="err" id="e-type" role="alert"></span></div>
        <div class="f"><label for="f-msg">{self.t('f.msg')}</label><textarea id="f-msg" name="message" rows="5" dir="auto" placeholder="{self.a('f.ph_msg')}" required></textarea><span class="err" id="e-msg" role="alert"></span></div>
        <p class="inq-note">{self.t('f.consent_a')}<a class="link" href="privacy.html">{self.t('f.consent_link')}</a>{self.t('f.consent_b')}</p>
        <button class="btn btn-wa" type="submit">{self.t('f.submit')}</button>
        <p class="ok" id="inq-ok" role="status"></p>
      </form>
    </div>
  </div>
</section>"""

    def footer(self):
        T = self.T
        nav = [("home", "nav.home"), ("about", "nav.about"), ("experience", "nav.experience"), ("services", "nav.services"),
               ("industries", "nav.industries"), ("international", "nav.international"), ("gallery", "nav.gallery"), ("contact", "nav.contact")]
        lis = "".join(f'<li{" data-gallery hidden" if i == "gallery" else ""}><a href="#{i}">{self.t(k)}</a></li>' for i, k in nav)
        return f"""<footer class="site">
  <div class="wrap">
    <div class="f-grid">
      <div>
        <p class="f-name">ELSAYED ELLAKKA</p>
        <p class="f-rank">{self.t('rank')}</p>
        <p>{self.t('tagline')}</p>
      </div>
      <nav aria-label="{self.a('a11y.nav_footer')}">
        <h2 class="f-h">{self.t('ft.nav')}</h2>
        <ul>{lis}</ul>
      </nav>
      <div>
        <h2 class="f-h">{self.t('ft.contact')}</h2>
        <ul>
          <li><a href="{self.wa}" target="_blank" rel="noopener noreferrer">{self.t('ft.wa')}</a></li>
          <li><a href="mailto:{EMAIL}">{self.t('ft.email')}</a></li>
          <li><a href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">{self.t('ft.linkedin')}</a></li>
          <li>{self.t('ft.loc')}</li>
        </ul>
      </div>
      <div>
        <h2 class="f-h">{self.t('ft.legal')}</h2>
        <ul><li><a href="privacy.html">{self.t('ft.privacy')}</a></li><li><a href="terms.html">{self.t('ft.terms')}</a></li></ul>
      </div>
    </div>
    <div class="f-base">
      <p>© <span id="year">2026</span> Elsayed Ellakka. {self.t('ft.rights')}</p>
      <p class="credit" lang="en" dir="ltr">Created by <a href="{CREDIT_URL}">Omar Osama</a></p>
    </div>
  </div>
</footer>"""

    def tail(self):
        T, c = self.T, self.c
        ui = {
            "lang": c, "rtl": self.rtl, "root": self.R, "wa": WA_BASE,
            "t": {k: T[k] for k in ("a11y.menu_open", "a11y.menu_close", "a11y.view_larger", "gal.all", "f.err_name", "f.err_email",
                                    "f.err_type", "f.err_msg", "f.ok", "f.blocked", "t.copied", "t.copy_fail", "ct.copied")},
            "cats": {f"c{i}": T[f"gal.c{i}"] for i in range(1, 6)},
        }
        data = ""
        if c == "en":
            ld = {}
            for o in CODES[1:]:
                D = DICT[o]
                ld[o] = {"url": rel("en", o), "dir": D["dir"], "html": HTML_LANG[o], "native": D["native"], "msg": D["lang.popup_msg"],
                         "btn": D["lang.popup_btn"], "aria": D["lang.popup_aria"], "close": D["lang.popup_close"], "cont": D["lang.continue"]}
            data = f'\n<script type="application/json" id="lang-data">{json.dumps(ld, ensure_ascii=False)}</script>'
        return f"""<a class="wa-float" href="{self.wa}" target="_blank" rel="noopener noreferrer" aria-label="{self.a('a11y.wa_float')}">{SVG['wa']}</a>
<button class="icon-btn top" id="top" type="button" aria-label="{self.a('a11y.top')}">{SVG['up']}</button>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="{self.a('a11y.lb')}" aria-hidden="true">
  <button class="icon-btn x" type="button" id="lb-x" aria-label="{self.a('a11y.lb_close')}">{SVG['x']}</button>
  <button class="icon-btn prev" type="button" id="lb-p" aria-label="{self.a('a11y.lb_prev')}">{SVG['prev']}</button>
  <button class="icon-btn next" type="button" id="lb-n" aria-label="{self.a('a11y.lb_next')}">{SVG['next']}</button>
  <figure><img id="lb-img" alt=""><figcaption id="lb-cap"></figcaption></figure>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
{WA_SYMBOL}
<script type="application/json" id="ui">{json.dumps(ui, ensure_ascii=False)}</script>{data}
<script src="{self.R}js/gallery-data.js?v={VER}"></script>
<script src="{self.R}js/main.js?v={VER}"></script>
<script src="{self.R}js/lang.js?v={VER}"></script>
</body>
</html>
"""

    def home(self):
        T = self.T
        body = "\n\n".join([self.hero(), self.about(), self.who(), self.services(), self.experience(), self.education(),
                            self.industries(), self.international(), self.engagements(), self.gallery(), self.contact()])
        return (self.head(T["meta.title"], T["meta.desc"], page_url(self.c)) + "\n<body>\n" + self.header() +
                f'\n\n<main id="main">\n\n{body}\n</main>\n\n' + self.footer() + "\n\n" + self.tail())

    # ---------------------------------------------------------------- legal pages
    def legal(self, name):
        T = self.T
        pre = "pv" if name == "privacy" else "tm"
        title = f"{T[pre + '.title']} | Elsayed Ellakka"
        secs = []
        n = 1
        while f"{pre}.{n}.h" in T:
            if f"{pre}.{n}.p" in T:
                p = self.t(f"{pre}.{n}.p")
            elif f"{pre}.{n}.link" in T:
                p = f'{self.t(f"{pre}.{n}.pa")}<a class="link" href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">{self.t(f"{pre}.{n}.link")}</a>{self.t(f"{pre}.{n}.pb")}'
            else:
                p = f'{self.t(f"{pre}.{n}.pa")}<a class="link" href="mailto:{EMAIL}">{ltr(EMAIL)}</a>{self.t(f"{pre}.{n}.pb")}'
            secs.append(f"<section><h2>{self.t(f'{pre}.{n}.h')}</h2><p>{p}</p></section>")
            n += 1
        other = "terms" if name == "privacy" else "privacy"
        items = []
        for o in CODES:
            cur = ' aria-current="true"' if o == self.c else ""
            items.append(f'<li><a href="{rel(self.c, o, name + ".html")}" lang="{HTML_LANG[o]}" hreflang="{o}"{cur}>{esc(DICT[o]["native"])}</a></li>')
        langs = "".join(items)
        head = self.head(title, T[pre + ".desc"], legal_url(self.c, name), legal=name, home=False)
        return f"""{head}
<body class="legal-page">
<a class="skip" href="#main">{self.t('a11y.skip')}</a>
<header class="site"><div class="wrap nav"><a class="brand" href="./" aria-label="{self.a('lg.back')}"><b>ELSAYED ELLAKKA</b><span>{self.t('rank')}</span></a>
<div class="tools"><a class="btn btn-ghost" href="./">{self.t('lg.back')}</a></div></div></header>
<main id="main" class="wrap legal">
  <p class="eyebrow">{self.t('lg.label')}</p>
  <h1>{self.t(pre + '.title')}</h1>
  <p class="note">{self.t('lg.updated')}</p>
  {''.join(secs)}
  <nav class="legal-nav" aria-label="{self.a('a11y.lang')}"><h2 class="f-h">{self.t('a11y.lang')}</h2><ul class="lang-inline">{langs}</ul></nav>
</main>
<footer class="site"><div class="wrap"><div class="f-base">
  <p>© <span id="year">2026</span> Elsayed Ellakka. {self.t('ft.rights')}</p>
  <p class="credit" lang="en" dir="ltr">Created by <a href="{CREDIT_URL}">Omar Osama</a></p>
</div></div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear()</script>
</body>
</html>
"""


def write(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    print("wrote", path)


def build_404():
    blocks, fonts = [], FONTS["en"]
    for c in CODES:
        T = DICT[c]
        hid = "" if c == "en" else " hidden"
        blocks.append(f'<section class="nf" data-nf="{c}" lang="{HTML_LANG[c]}" dir="{T["dir"]}"{hid}>'
                      f'<p class="eyebrow">{esc(T["nf.code"])}</p><h1>{esc(T["nf.title"])}</h1><p>{esc(T["nf.text"])}</p>'
                      f'<a class="btn btn-primary" href="{"" if c == "en" else c + "/"}">{esc(T["nf.btn"])}</a></section>')
    return f"""<!doctype html>
<html lang="en" data-lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="/ElSayed-Ellakka/">
<title>404 | Elsayed Ellakka</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#142536">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&amp;display=swap">
<link rel="stylesheet" href="css/styles.css?v={VER}">
</head>
<body class="nf-page">
<main class="wrap">
{chr(10).join(blocks)}
</main>
<script>
(function(){{var L=['en','ar','zh','ko','fr','ur'],p=location.pathname.split('/'),c=null,i;
for(i=0;i<p.length;i++)if(L.indexOf(p[i])>0){{c=p[i];break}}
if(!c)try{{var s=localStorage.getItem('ee-lang');if(L.indexOf(s)>0)c=s}}catch(e){{}}
if(!c)return;var n=document.querySelectorAll('[data-nf]');
for(i=0;i<n.length;i++)n[i].hidden=n[i].getAttribute('data-nf')!==c;
document.documentElement.setAttribute('data-lang',c)}})();
</script>
</body>
</html>
"""


def build_sitemap():
    urls = []
    groups = [(lambda c: page_url(c), 1.0, "monthly"), (lambda c: legal_url(c, "privacy"), 0.3, "yearly"), (lambda c: legal_url(c, "terms"), 0.3, "yearly")]
    for fn, prio, freq in groups:
        for c in CODES:
            alts = "\n".join(f'    <xhtml:link rel="alternate" hreflang="{o}" href="{fn(o)}"/>' for o in CODES)
            alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{fn("en")}"/>'
            urls.append(f"  <url>\n    <loc>{fn(c)}</loc>\n    <lastmod>{LASTMOD}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio if c == 'en' else (prio * 0.9 if prio == 1.0 else prio)}</priority>\n{alts}\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


def main():
    for c in CODES:
        pg = Page(c)
        folder = "" if c == "en" else f"{c}/"
        write(f"{folder}index.html", pg.home())
        write(f"{folder}privacy.html", pg.legal("privacy"))
        write(f"{folder}terms.html", pg.legal("terms"))
    write("404.html", build_404())
    write("sitemap.xml", build_sitemap())
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
    write("llms.txt", f"""# Elsayed Ellakka

> Professional website of Major General Engineer (Ret.) Elsayed Ellakka, an Egyptian senior consultant in international business development, engineering and industrial cooperation, and logistics. Based in Cairo, Egypt.

Available in six languages. English is the default.

- English: {page_url('en')}
- العربية (Arabic): {page_url('ar')}
- 中文 (Simplified Chinese): {page_url('zh')}
- 한국어 (Korean): {page_url('ko')}
- Français (French): {page_url('fr')}
- اردو (Urdu): {page_url('ur')}

Notes: Dates and institutions that are not yet verified are marked "awaiting verification". Regions listed under International Engagement are areas of interest, not offices or completed projects.
""")


if __name__ == "__main__":
    main()
