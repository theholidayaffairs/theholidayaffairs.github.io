"""
Static site builder for The Holiday Affairs.

Reads:
  content/tours.json         – tour list, menu groups, home page sections, legacy redirects
  content/tours/<key>.json   – full content of each tour (itinerary, FAQ, SEO …)
  Asset/js/site-config.js    – phone numbers / WhatsApp used for no-JS fallback links

Writes:
  tours/<slug>/index.html             – one landing page per tour
  Asset/js/tours-data.js              – menu data used by the navbar
  Asset/img/tours/<key>/placeholder.svg
  index.html                          – destination cards between BUILD markers
  sitemap.xml
  legacy destination pages            – redirect stubs

Usage (from the THA folder):  python tools/build.py
"""
import html
import json
import os
import re
from urllib.parse import quote
from reviews import render_review_section

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_VERSION = "5"


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf8") as f:
        return f.read()


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf8", newline="\n") as f:
        f.write(text)


def esc(s):
    return html.escape(s or "", quote=True)


def load_config():
    js = read("Asset/js/site-config.js")
    start = js.index("{", js.index("THA_CONFIG"))
    return json.JSONDecoder().raw_decode(js, start)[0]


def relativize(text, depth):
    """Turn root paths (/Asset/..., /tours/x/) into paths relative to a page `depth` folders deep,
    so pages work both on GitHub Pages and when opened directly from disk (file://)."""
    prefix = "../" * depth

    def local(path):
        path_part, sep, frag = path.partition("#")
        if path_part == "" or path_part.endswith("/"):
            path_part += "index.html"
        return f"{prefix}{path_part}{sep}{frag}"

    text = re.sub(r'\b(href|src)="/(?!/)([^"]*)"', lambda m: f'{m.group(1)}="{local(m.group(2))}"', text)
    return re.sub(r"this\.src='/(?!/)", f"this.src='{prefix}", text)


CONFIG = load_config()
REGISTRY = json.loads(read("content/tours.json"))
GROUPS = {g["id"]: g["label"] for g in REGISTRY["groups"]}
SITE = CONFIG["siteUrl"].rstrip("/")


def load_tours():
    tours = {}
    for meta in REGISTRY["tours"]:
        t = dict(meta)
        t.setdefault("status", "live")
        if t["status"] == "live":
            content = json.loads(read(f"content/tours/{t['key']}.json"))
            t["content"] = content
            t["slug"] = t.get("slug") or content["seo"]["slug"]
            t["url"] = f"/tours/{t['slug']}/"
        else:
            t["url"] = ""
        tours[t["key"]] = t
    return tours


def wa_href(text):
    return f"https://wa.me/{CONFIG['whatsapp']}?text={quote(text)}"


def img_src(tour, n):
    path = tour.get("images", {}).get(str(n)) or f"/Asset/img/tours/{tour['key']}/{n}.jpg"
    if path.startswith("/") and not os.path.exists(os.path.join(ROOT, path.lstrip("/"))):
        return f"/Asset/img/tours/{tour['key']}/placeholder.svg"
    return path


def abs_url(path):
    return SITE + path if path.startswith("/") else path


def img_tag(tour, n, alt, cls="", eager=False):
    fallback = f"/Asset/img/tours/{tour['key']}/placeholder.svg"
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    cls_attr = f' class="{cls}"' if cls else ""
    return (f'<img src="{esc(img_src(tour, n))}" alt="{esc(alt)}"{cls_attr} {loading} decoding="async" '
            f'onerror="this.onerror=null;this.src=\'{fallback}\'">')


KEEP_CAPS = {"ILP", "PAP", "UNESCO", "SDF", "MYR", "KL", "NJP", "MDAC"}


def nice_title(s):
    """Convert ALL-CAPS words from the source document to Title Case, keeping known acronyms."""
    def fix(word):
        core = "".join(ch for ch in word if ch.isalpha())
        if len(core) >= 2 and core.isupper() and core not in KEEP_CAPS:
            i = next(k for k, ch in enumerate(word) if ch.isalpha())
            return word[:i + 1] + word[i + 1:].lower()
        return word
    return " ".join(fix(w) for w in (s or "").split(" "))


def render_blocks(blocks, list_cls="tick-list"):
    out = []
    for b in blocks:
        if b["type"] == "p":
            out.append(f"<p>{esc(b['text'])}</p>")
        elif b["type"] == "h":
            out.append(f'<h4 class="block-heading">{esc(nice_title(b["text"]))}</h4>')
        elif b["type"] == "ul":
            items = "".join(f"<li>{esc(i)}</li>" for i in b["items"])
            out.append(f'<ul class="{list_cls}">{items}</ul>')
    return "\n".join(out)


def wa_button(text, label, cls="btn-whatsapp"):
    return (f'<a class="btn {cls}" data-wa="{esc(text)}" href="{esc(wa_href(text))}" target="_blank" rel="noopener">'
            f'<i class="fab fa-whatsapp me-2" aria-hidden="true"></i>{esc(label)}</a>')


def phone_links():
    return "".join(
        f'<a class="price-phone" data-phone="{i}" href="tel:{esc(p["tel"])}"><i class="fas fa-phone-alt" aria-hidden="true"></i>'
        f'<span>{esc(p["display"])}</span></a>' for i, p in enumerate(CONFIG["phones"]))


def duration_long(d):
    n, dd = [x.strip() for x in d.split("/")]
    return f"{n[:-1]} Nights / {dd[:-1]} Days"


def price_box(tour, wa_text, extra_cls=""):
    label = f"{tour['name']} Tour Package ({tour['duration']})"
    return f"""
<div class="price-box {extra_cls}">
  <div class="price-box-head">
    <i class="fas fa-tags" aria-hidden="true"></i>
    <div><span class="price-box-kicker">Call us for the</span><strong>Best Price</strong></div>
  </div>
  <p class="small mb-3">Share your travel dates and group size – we'll send you a customised {esc(tour['name'])} quotation.</p>
  <div class="price-phones">{phone_links()}</div>
  {wa_button(wa_text, "Chat on WhatsApp", "btn-whatsapp w-100 mt-2")}
  <button type="button" class="btn btn-brand w-100 mt-2" data-bs-toggle="modal" data-bs-target="#contactModal"
          data-enquiry="{esc(label)}"><i class="fas fa-paper-plane me-2" aria-hidden="true"></i>Send an Enquiry</button>
  <ul class="quick-facts">
    <li><i class="far fa-clock" aria-hidden="true"></i><span>{esc(duration_long(tour['duration']))}</span></li>
    <li><i class="fas fa-map-marker-alt" aria-hidden="true"></i><span>{esc(GROUPS[tour['group']])}</span></li>
    <li><i class="fas fa-sliders-h" aria-hidden="true"></i><span>Fully customisable</span></li>
  </ul>
</div>"""


def head(title, description, canonical, og_image, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{esc(title)}</title>
    <meta name="description" content="{esc(description)}" />
    <meta name="robots" content="index, follow" />
    <link rel="canonical" href="{esc(canonical)}" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="{esc(title)}" />
    <meta property="og:description" content="{esc(description)}" />
    <meta property="og:url" content="{esc(canonical)}" />
    <meta property="og:image" content="{esc(og_image)}" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" type="image/png" href="/Asset/img/logo.png" />
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet" />
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
    <link rel="stylesheet" href="/Asset/css/styles.css?v={ASSET_VERSION}" />
{extra}</head>"""


SCRIPTS = f"""
    <div id="floating-buttons-placeholder"></div>
    <div id="footer-placeholder"></div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/@emailjs/browser@3/dist/email.min.js"></script>
    <script src="/Asset/js/site-config.js?v={ASSET_VERSION}"></script>
    <script src="/Asset/js/tours-data.js?v={ASSET_VERSION}"></script>
    <script src="/Asset/js/Template/navbar.js?v={ASSET_VERSION}" defer></script>
    <script src="/Asset/js/Template/footer.js?v={ASSET_VERSION}" defer></script>
    <script src="/Asset/js/Template/floating-button.js?v={ASSET_VERSION}" defer></script>
    <script src="/Asset/js/Template/contact-modal.js?v={ASSET_VERSION}" defer></script>
    <script src="/Asset/js/site.js?v={ASSET_VERSION}" defer></script>
    <script src="/Asset/js/Template/reviews.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
"""


def json_ld(tour):
    c = tour["content"]
    url = SITE + tour["url"]
    blocks_text = lambda blocks: " ".join(b.get("text") or " ".join(b.get("items", [])) for b in blocks)
    objs = [
        {
            "@context": "https://schema.org", "@type": "TouristTrip",
            "name": c["seo"].get("title", tour["name"]), "description": c["seo"].get("description", ""),
            "url": url, "image": abs_url(img_src(tour, 1)),
            "provider": {"@type": "TravelAgency", "name": "The Holiday Affairs", "url": SITE + "/"},
            "itinerary": {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": d["day"], "name": f"Day {d['day']}: {nice_title(d['title'])}"}
                for d in c["days"]]},
        },
        {
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": tour["name"], "item": url},
            ],
        },
    ]
    if c["faq"]:
        objs.append({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": f["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": blocks_text(f["a"])}} for f in c["faq"]],
        })
    return "".join(f'    <script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>\n' for o in objs)


def render_tour(tour, reviews):
    c = tour["content"]
    name = tour["name"]
    tour_label = f"{name} Tour Package ({tour['duration']})"
    wa_text = f"Hi! I'm interested in the {tour_label}. Please share the details."
    seo = c["seo"]

    # Itinerary with a full-width photo after every second day (photos 4, 5, 6)
    days_html, photo_n = [], 4
    for i, d in enumerate(c["days"], start=1):
        sub = f'<p class="day-subtitle">{esc(d["subtitle"])}</p>' if d.get("subtitle") else ""
        stay = (f'<p class="day-stay"><i class="fas fa-bed me-2" aria-hidden="true"></i>Overnight: {esc(d["overnight"])}</p>'
                if d["overnight"] else "")
        days_html.append(f"""
              <article class="day-card" id="day-{d['day']}">
                <div class="day-badge"><span>Day</span><strong>{d['day']:02d}</strong></div>
                <div class="day-body">
                  <h3 class="day-title">{esc(nice_title(d['title']))}</h3>
                  {sub}
                  {render_blocks(d['blocks'])}
                  {stay}
                </div>
              </article>""")
        if i % 2 == 0 and i != len(c["days"]) and photo_n <= 6:
            days_html.append(f"""
              <figure class="day-photo">{img_tag(tour, photo_n, f"{name} – day {i} highlight")}</figure>""")
            photo_n += 1

    itin_intro = "".join(f"<p>{esc(p)}</p>" for p in c.get("itinerary_intro", []))

    extra = ""
    if c["extra_sections"]:
        cols = "".join(f"""
              <div class="col-md-6"><div class="info-card h-100">
                <h3 class="h5">{esc(nice_title(e['title']))}</h3>{render_blocks(e['blocks'], 'tick-list' if ('nclusion' in e['title'] or 'Covered' in e['title']) else 'cross-list')}
              </div></div>""" for e in c["extra_sections"])
        extra = f"""
          <section class="tour-section" id="inclusions">
            <div class="row g-4">{cols}
            </div>
          </section>"""

    best = ""
    bt = c.get("best_time")
    if bt:
        seasons = "".join(f"""
              <div class="col-sm-6"><div class="season-card h-100">
                <span class="season-name"><i class="far fa-calendar-alt me-2" aria-hidden="true"></i>{esc(s['name'])}</span>
                <p class="mb-0">{esc(s['text'])}</p>
              </div></div>""" for s in bt["seasons"])
        intro = "".join(f"<p>{esc(p)}</p>" for p in bt["intro"])
        notes = "".join(f'<p class="note"><i class="fas fa-info-circle me-2" aria-hidden="true"></i>{esc(p)}</p>'
                        for p in bt["notes"])
        best = f"""
          <section class="tour-section" id="best-time">
            <h2 class="tour-h2">{esc(nice_title(bt['title']))}</h2>
            {intro}
            <div class="row g-3">{seasons}
            </div>
            {notes}
          </section>"""

    faq = ""
    if c["faq"]:
        items = "".join(f"""
              <div class="accordion-item">
                <h3 class="accordion-header">
                  <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#faq-{i}" aria-expanded="false" aria-controls="faq-{i}">{esc(f['q'])}</button>
                </h3>
                <div id="faq-{i}" class="accordion-collapse collapse" data-bs-parent="#faqAccordion">
                  <div class="accordion-body">{render_blocks(f['a'])}</div>
                </div>
              </div>""" for i, f in enumerate(c["faq"], start=1))
        faq = f"""
          <section class="tour-section" id="faq">
            <h2 class="tour-h2">{esc(nice_title(c['faq_title']) or 'Frequently Asked Questions')}</h2>
            <div class="accordion faq-accordion" id="faqAccordion">{items}
            </div>
          </section>"""

    why = ""
    if c.get("why"):
        why = f"""
          <section class="tour-section why-section" id="why-us">
            <h2 class="tour-h2">{esc(nice_title(c['why']['title']))}</h2>
            {render_blocks(c['why']['blocks'])}
          </section>"""

    highlights = "".join(f"<li>{esc(h)}</li>" for h in c["highlights"])
    hl_note = f'<p class="note">{esc(c["highlights_note"])}</p>' if c.get("highlights_note") else ""
    intro = "".join(f"<p>{esc(p)}</p>" for p in c["intro"])
    subnav = '<a href="#overview">Overview</a><a href="#highlights">Highlights</a><a href="#itinerary">Itinerary</a>'
    subnav += '<a href="#inclusions">Inclusions</a>' if extra else ""
    subnav += '<a href="#best-time">Best Time</a>' if best else ""
    subnav += '<a href="#faq">FAQ</a>' if faq else ""
    subnav += '<a href="#why-us">Why Us</a>' if why else ""

    body = f"""
<body data-tour="{esc(tour_label)}">
    <div id="navbar-placeholder"></div>

    <header class="tour-hero">
      {img_tag(tour, 1, f"{name} tour package – The Holiday Affairs", "tour-hero-img", eager=True)}
      <div class="tour-hero-overlay">
        <div class="container">
          <nav aria-label="breadcrumb">
            <ol class="breadcrumb hero-breadcrumb">
              <li class="breadcrumb-item"><a href="/">Home</a></li>
              <li class="breadcrumb-item"><a href="/#destinations">{esc(GROUPS[tour['group']])}</a></li>
              <li class="breadcrumb-item active" aria-current="page">{esc(name)}</li>
            </ol>
          </nav>
          <span class="hero-chip"><i class="far fa-clock me-1" aria-hidden="true"></i>{esc(duration_long(tour['duration']))}</span>
          <h1 class="tour-title">{esc(tour['heading'])}</h1>
          <p class="tour-tagline">{esc(tour['tagline'])}</p>
          <div class="d-flex flex-wrap gap-2 mt-3">
            {wa_button(wa_text, "WhatsApp Us")}
            <button type="button" class="btn btn-brand" data-bs-toggle="modal" data-bs-target="#contactModal" data-enquiry="{esc(tour_label)}">
              <i class="fas fa-paper-plane me-2" aria-hidden="true"></i>Enquire Now</button>
          </div>
        </div>
      </div>
    </header>

    <nav class="tour-subnav" aria-label="Page sections">
      <div class="container">{subnav}</div>
    </nav>

    <main class="container tour-main">
      <div class="row g-4 g-xl-5">
        <div class="col-lg-8">
          <section class="tour-section" id="overview">
            <h2 class="tour-h2">{esc(nice_title(c['title']))}</h2>
            {intro}
          </section>
          {price_box(tour, wa_text, "d-lg-none mb-4")}

          <section class="tour-section" id="highlights">
            <h2 class="tour-h2">{esc(nice_title(c['highlights_title']) or 'Tour Highlights')}</h2>
            <ul class="highlight-list">{highlights}</ul>
            {hl_note}
            <div class="row g-3 mt-1">
              <div class="col-6"><figure class="photo-tile">{img_tag(tour, 2, f"{name} – sightseeing")}</figure></div>
              <div class="col-6"><figure class="photo-tile">{img_tag(tour, 3, f"{name} – landscape")}</figure></div>
            </div>
          </section>

          <section class="tour-section" id="itinerary">
            <div class="itinerary-head">
              <h2 class="tour-h2 mb-0">{esc(nice_title(c['itinerary_title']) or 'Itinerary')}</h2>
              {wa_button(wa_text, "Get this itinerary on WhatsApp", "btn-whatsapp btn-sm")}
            </div>
            {itin_intro}
            <div class="timeline">{''.join(days_html)}
            </div>
            <div class="itinerary-end">
              <p class="mb-2 fw-semibold">Like this itinerary? We'll customise it around your dates, hotels and budget.</p>
              {wa_button(wa_text, "Customise on WhatsApp")}
            </div>
          </section>
          {extra}{best}{faq}{why}

          <section class="tour-section">
            <div class="row g-3">
              <div class="col-6"><figure class="photo-tile">{img_tag(tour, 7, f"{name} – travel experience")}</figure></div>
              <div class="col-6"><figure class="photo-tile">{img_tag(tour, 8, f"{name} – holiday memories")}</figure></div>
            </div>
          </section>

          <section class="cta-band">
            <h2>Plan Your {esc(name)} Holiday with The Holiday Affairs</h2>
            <p>Explore. Experience. Remember. Tell us your travel dates and preferences – we'll take care of the rest.</p>
            <div class="d-flex flex-wrap justify-content-center gap-2">
              <button type="button" class="btn btn-light btn-lg" data-bs-toggle="modal" data-bs-target="#contactModal" data-enquiry="{esc(tour_label)}">Enquire Now</button>
              {wa_button(wa_text, "WhatsApp Us", "btn-whatsapp btn-lg")}
            </div>
          </section>
        </div>

        <aside class="col-lg-4 d-none d-lg-block">
          <div class="sticky-aside">{price_box(tour, wa_text)}</div>
        </aside>
      </div>
    </main>
"""
    title = seo.get("title") or f"{name} Tour Package | The Holiday Affairs"
    desc = seo.get("description") or c["intro"][0][:155]
    return (head(title, desc, SITE + tour["url"], abs_url(img_src(tour, 1)), json_ld(tour)) + body +
            render_review_section(reviews) + SCRIPTS)


def card(tour):
    if tour["status"] == "live":
        media = (f'<a href="{tour["url"]}" class="dest-card-img" aria-label="{esc(tour["name"])}">'
                 f'{img_tag(tour, 1, tour["name"] + " holiday package")}'
                 f'<span class="dest-badge">{esc(tour["duration"])}</span></a>')
        cta = (f'<a class="btn btn-outline-brand btn-sm" href="{tour["url"]}">Know More '
               f'<i class="fas fa-arrow-right ms-1" aria-hidden="true"></i></a>')
    else:
        media = (f'<div class="dest-card-img">{img_tag(tour, 1, tour["name"] + " holiday")}'
                 f'<span class="dest-badge dest-badge-soon">Coming Soon</span></div>')
        cta = (f'<button type="button" class="btn btn-outline-brand btn-sm" data-bs-toggle="modal" '
               f'data-bs-target="#contactModal" data-enquiry="{esc(tour["name"])} holiday">Enquire Now</button>')
    return f"""
          <div class="col-sm-6 col-lg-4">
            <article class="dest-card">
              {media}
              <div class="dest-card-body">
                <span class="dest-region">{esc(GROUPS[tour['group']])}</span>
                <h3 class="dest-name">{esc(tour['name'])}</h3>
                <p class="dest-text">{esc(tour['card'])}</p>
                {cta}
              </div>
            </article>
          </div>"""


def render_home_cards(tours):
    parts = []
    for i, sec in enumerate(REGISTRY["homeSections"]):
        cards = "".join(card(tours[k]) for k in sec["tours"])
        alt = " section-alt" if i % 2 else ""
        parts.append(f"""
    <section class="home-section dest-section{alt}" id="{sec['id']}">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title">{esc(sec['title'])}</h2>
          <p class="section-sub">{esc(sec['subtitle'])}</p>
        </div>
        <div class="row g-4 justify-content-center">{cards}
        </div>
      </div>
    </section>""")
    return "".join(parts)


def update_home(tours, reviews):
    index = read("index.html")
    start, end = "<!-- BUILD:DESTINATIONS -->", "<!-- /BUILD:DESTINATIONS -->"
    if start not in index or end not in index:
        raise SystemExit("index.html is missing the BUILD:DESTINATIONS markers")
    pre, rest = index.split(start, 1)
    _, post = rest.split(end, 1)
    index = pre + start + render_home_cards(tours) + "\n    " + end + post
    review_start, review_end = "<!-- BUILD:REVIEWS -->", "<!-- /BUILD:REVIEWS -->"
    if review_start not in index or review_end not in index:
        raise SystemExit("index.html is missing the BUILD:REVIEWS markers")
    pre, rest = index.split(review_start, 1)
    _, post = rest.split(review_end, 1)
    index = pre + review_start + render_review_section(reviews) + "\n    " + review_end + post
    write("index.html", relativize(index, 0))


def placeholder_svg(name):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f4c5c"/><stop offset="1" stop-color="#f6a54b"/></linearGradient>
  </defs>
  <rect width="1200" height="800" fill="url(#sky)"/>
  <circle cx="900" cy="250" r="70" fill="#ffe3b3" opacity=".85"/>
  <path d="M0 620 L220 380 L380 540 L560 300 L760 560 L900 430 L1200 650 L1200 800 L0 800Z" fill="#0b3a46" opacity=".85"/>
  <path d="M0 700 L180 560 L360 660 L600 500 L820 680 L1000 590 L1200 700 L1200 800 L0 800Z" fill="#082a33"/>
  <text x="600" y="380" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" font-size="64" font-weight="700" fill="#fff">{esc(name)}</text>
  <text x="600" y="440" text-anchor="middle" font-family="Poppins, Arial, sans-serif" font-size="28" fill="#fff" opacity=".85">The Holiday Affairs</text>
</svg>
"""


def tours_data_js(tours):
    data = {
        "groups": REGISTRY["groups"],
        "tours": [{"key": t["key"], "name": t.get("menuName") or t["name"], "group": t["group"],
                   "url": t["url"].lstrip("/") + "index.html" if t["url"] else "",
                   "status": t["status"], "duration": t.get("duration", "")}
                  for t in tours.values()],
    }
    return ("/* Generated by tools/build.py – do not edit by hand. Edit content/tours.json and re-run the build. */\n"
            f"window.THA_TOURS = {json.dumps(data, ensure_ascii=False, indent=2)};\n")


def redirect_page(target, depth):
    local = relativize(f'href="{target}"', depth)[6:-1]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Redirecting… | The Holiday Affairs</title>
    <meta name="robots" content="noindex, follow" />
    <link rel="canonical" href="{esc(SITE + target)}" />
    <meta http-equiv="refresh" content="0; url={esc(local)}" />
    <script>location.replace({json.dumps(local)});</script>
</head>
<body>
    <p>This page has moved. <a href="{esc(local)}">Continue to the new page</a>.</p>
</body>
</html>
"""


def sitemap(tours):
    urls = [("/", "1.0")] + [(t["url"], "0.9") for t in tours.values() if t["status"] == "live"] + [
        ("/legal/terms%26conditions.html", "0.3"), ("/legal/privacypolicy.html", "0.3"),
        ("/legal/disclaimer.html", "0.3")]
    body = "".join(f"    <url>\n        <loc>{SITE}{u}</loc>\n        <priority>{p}</priority>\n    </url>\n"
                   for u, p in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n'


def main():
    tours = load_tours()
    reviews = json.loads(read("content/reviews.json"))
    for t in tours.values():
        write(f"Asset/img/tours/{t['key']}/placeholder.svg", placeholder_svg(t["name"]))
        if t["status"] == "live":
            write(f"tours/{t['slug']}/index.html", relativize(render_tour(t, reviews), 2))
    write("Asset/js/tours-data.js", tours_data_js(tours))
    update_home(tours, reviews)
    write("sitemap.xml", sitemap(tours))
    for old, target in REGISTRY["redirects"].items():
        target = target if target.startswith("/") else tours[target]["url"]
        write(old, redirect_page(target, old.count("/")))
    for page in ("legal/privacypolicy.html", "legal/disclaimer.html", "legal/terms&conditions.html"):
        write(page, relativize(re.sub(r'\s*<base href="/">', "", read(page)), 1))
    live = sum(1 for t in tours.values() if t["status"] == "live")
    print(f"Built {live} tour pages, {len(tours) - live} coming-soon cards, {len(REGISTRY['redirects'])} redirects.")


if __name__ == "__main__":
    main()
