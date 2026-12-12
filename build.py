#!/usr/bin/env python3
"""Builds the Hrid Digital Group website.

Each page lives in src/pages/<name>.html. The first lines are settings:
    <!-- title: Page title -->
    <!-- description: One sentence for Google and link previews -->
    <!-- nav: services -->        (which menu item to highlight, optional)
Everything after them is the page body. This script wraps every page in the
shared header and footer and writes the finished site into site/.

Run:  python3 build.py            -> site/   (the real website)
      python3 build.py --preview  -> preview/ (copy for the Claude preview link)
"""
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
PAGES = ROOT / "src" / "pages"
DOMAIN = "https://hriddigitalgroup.com"

# Settings used across the site. Change contact details here once.
SITE = {
    "name": "Hrid Digital Group",
    "tagline": "Grow · Scale · Succeed",
    "email": "info@hriddigitalgroup.com",
    "phone": "+91 94041 26138",
    "phone_raw": "+919404126138",
    "whatsapp": "https://wa.me/919404126138",
    "linkedin": "https://www.linkedin.com/company/hrid-digital-group/",
    "year": date.today().year,
}

# Set to False before launch to hide the "draft" bar on every page.
# Version tag added to style.css/main.js links so browsers fetch the new
# files after every change instead of showing an old cached copy.
import hashlib
ASSET_V = hashlib.md5(b"".join((ROOT / "site" / "assets" / n).read_bytes() for n in ("style.css", "main.js"))).hexdigest()[:8]

SHOW_DRAFT_BAR = True

# Google Tag Manager container. GA4 and Google Ads tags are set up inside
# Tag Manager (tagmanager.google.com), not here. Leave empty to leave it out.
GTM_ID = "GTM-K25BXNK5"
# GA4 Measurement ID, loaded directly with gtag.js so Analytics works without
# extra setup in Tag Manager. Do NOT also add a GA4 tag in Tag Manager
# (visits would be counted twice).
GA_ID = "G-ZJ167RF78L"


def ga_head():
    if not GA_ID:
        return ""
    return f"""<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('config', '{GA_ID}');
</script>
"""


def gtm_head():
    if not GTM_ID:
        return ""
    return f"""<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','{GTM_ID}');</script>
<!-- End Google Tag Manager -->
"""


def gtm_body():
    if not GTM_ID:
        return ""
    return f"""<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
"""

NAV = [
    ("services", "services.html", "Services"),
    ("industries", "industries.html", "Industries"),
    # ("case-studies", "case-studies.html", "Case Studies"),  # hidden for now (Ashwini, 2026-12-06)
    ("pricing", "pricing.html", "Pricing"),
    ("about", "about.html", "About"),
    ("blog", "blog.html", "Blog"),
    ("contact", "contact.html", "Contact"),
]

FONTS = ("https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800"
         "&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap")


def header(active):
    items = "\n".join(
        f'        <li><a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a></li>'
        for key, href, label in NAV)
    draft = ('<div class="draft">Draft website. Sections marked "Sample" are examples '
             'to replace with your real details before launch.</div>\n') if SHOW_DRAFT_BAR else ""
    return f"""<a class="skip" href="#main">Skip to content</a>
{draft}<header class="site-header">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="Hrid Digital Group home">
      <img src="assets/logo-mark.png" alt="" width="87" height="40">
      <span>Hrid <b>Digital Group</b></span>
    </a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav class="nav" id="site-nav" aria-label="Main">
      <ul>
{items}
      </ul>
      <a class="btn accent sm" href="book-consultation.html">Book a Consultation</a>
    </nav>
  </div>
</header>"""


WA_ICON = """<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><path fill="currentColor" d="M16.04 3C8.86 3 3.03 8.82 3.03 16c0 2.3.6 4.53 1.74 6.5L3 29l6.68-1.75A12.96 12.96 0 0 0 16.04 29C23.2 29 29.04 23.18 29.04 16S23.2 3 16.04 3zm0 23.8c-1.98 0-3.92-.53-5.61-1.53l-.4-.24-3.97 1.04 1.06-3.87-.26-.4A10.76 10.76 0 0 1 5.23 16c0-5.96 4.85-10.8 10.81-10.8 5.96 0 10.8 4.84 10.8 10.8 0 5.96-4.84 10.8-10.8 10.8zm5.93-8.09c-.33-.16-1.93-.95-2.23-1.06-.3-.11-.52-.16-.73.16-.22.33-.84 1.06-1.03 1.27-.19.22-.38.25-.7.08-.33-.16-1.38-.51-2.62-1.62-.97-.86-1.62-1.93-1.81-2.26-.19-.33-.02-.5.14-.67.15-.15.33-.38.49-.57.16-.19.22-.33.33-.54.11-.22.05-.41-.03-.57-.08-.16-.73-1.76-1-2.41-.26-.63-.53-.55-.73-.56h-.62c-.22 0-.57.08-.87.41-.3.33-1.14 1.11-1.14 2.71s1.17 3.15 1.33 3.36c.16.22 2.3 3.5 5.56 4.91.78.34 1.39.54 1.86.69.78.25 1.49.21 2.05.13.63-.09 1.93-.79 2.2-1.55.27-.76.27-1.41.19-1.55-.08-.14-.3-.22-.62-.38z"/></svg>"""
LI_ICON = """<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>"""


def whatsapp_button():
    return f'<a class="wa-float js-wa" href="{SITE["whatsapp"]}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp" title="Chat with us on WhatsApp">{WA_ICON}</a>'


def footer():
    s = SITE
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot">
      <div>
        <img src="assets/logo-600.png" alt="Hrid Digital Group" width="220" height="140" loading="lazy">
        <p>Performance marketing for businesses of every size: paid ads, social media, local search and tracking, run by one accountable team.</p>
        <div class="foot-social">
          <a href="{s['linkedin']}" target="_blank" rel="noopener" aria-label="Hrid Digital Group on LinkedIn" title="LinkedIn">{LI_ICON}</a>
          <a class="js-wa" href="{s['whatsapp']}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp" title="WhatsApp">{WA_ICON}</a>
        </div>
      </div>
      <div>
        <h4>Company</h4>
        <ul>
          <li><a href="about.html">About Us</a></li>
          <li><a href="testimonials.html">Client Reviews</a></li>
          <li><a href="blog.html">Blog &amp; Resources</a></li>
        </ul>
      </div>
      <div>
        <h4>Services</h4>
        <ul>
          <li><a href="services.html#paid-media">Paid Media</a></li>
          <li><a href="services.html#social">Social Media &amp; YouTube</a></li>
          <li><a href="services.html#local">Google Business Profile</a></li>
          <li><a href="services.html#tracking">Analytics &amp; Tracking</a></li>
          <li><a href="industries.html">Industries We Serve</a></li>
          <li><a href="pricing.html">Pricing &amp; Packages</a></li>
        </ul>
      </div>
      <div>
        <h4>Get in touch</h4>
        <ul>
          <li><a href="mailto:{s['email']}">{s['email']}</a></li>
          <li><a href="tel:{s['phone_raw']}">{s['phone']}</a></li>
          <li><a class="js-wa" href="{s['whatsapp']}" target="_blank" rel="noopener">WhatsApp us</a></li>
          <li><a href="book-consultation.html">Book a Consultation</a></li>
        </ul>
      </div>
    </div>
    <div class="legal">
      <span>© {s['year']} Hrid Digital Group. All rights reserved.</span>
      <span>{s['tagline']}</span>
    </div>
  </div>
</footer>"""


MARQUEE = """<div class="marquee" aria-label="Platforms we manage">
  <div class="marquee-track">
    <div class="marquee-group"><span>Google Ads</span><span>Meta Ads</span><span>Amazon Ads</span><span>Local Services Ads</span><span>LinkedIn Ads</span><span>YouTube</span><span>Social Media</span><span>Google Business Profile</span><span>GA4 &amp; GTM</span><span>Conversion Tracking</span></div>
    <div class="marquee-group" aria-hidden="true"><span>Google Ads</span><span>Meta Ads</span><span>Amazon Ads</span><span>Local Services Ads</span><span>LinkedIn Ads</span><span>YouTube</span><span>Social Media</span><span>Google Business Profile</span><span>GA4 &amp; GTM</span><span>Conversion Tracking</span></div>
  </div>
</div>"""


def place_marquee(body):
    # The platforms strip sits right under each page's banner (or top of page if it has none)
    if "{{marquee}}" in body:
        return body.replace("{{marquee}}", MARQUEE)
    start = body.find('<div class="page-hero">')
    if start == -1:
        return MARQUEE + "\n" + body
    depth, i = 0, start
    for t in re.finditer(r"<div\b|</div>", body[start:]):
        depth += 1 if t.group(0) != "</div>" else -1
        if depth == 0:
            i = start + t.end()
            break
    return body[:i] + "\n</div>\n" + MARQUEE + '\n<div class="wrap">' + body[i:]


def cta_band():
    return """<div class="wrap">
  <div class="cta-band">
    <div>
      <h2>Ready to Get More From Your Marketing Budget?</h2>
      <p>Your ads should bring customers, not just clicks. Let's find what's holding your campaigns back.</p>
    </div>
    <div class="cta-side">
      <div class="btns">
        <a class="btn primary" href="book-consultation.html">Book a Consultation</a>
        <a class="btn ghost" href="contact.html">Talk to Our Team</a>
      </div>
    </div>
  </div>
</div>"""


ORG_JSONLD = """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"ProfessionalService","name":"Hrid Digital Group",
"url":"https://hriddigitalgroup.com","logo":"https://hriddigitalgroup.com/assets/logo-600.png",
"email":"info@hriddigitalgroup.com","telephone":"+919404126138","slogan":"Grow. Scale. Succeed.",
"description":"Digital marketing agency for Google Ads, Meta Ads, Amazon Ads, Local Services Ads, LinkedIn Ads, social media, YouTube, Google Business Profile and conversion tracking."}
</script>"""


def head(meta, page_name):
    path = "" if page_name == "index" else f"{page_name}.html"
    title = meta["title"] if page_name == "index" else f'{meta["title"]} | Hrid Digital Group'
    desc = meta.get("description", "")
    robots = '<meta name="robots" content="noindex">\n' if meta.get("robots") == "noindex" else ""
    return f"""<title>{title}</title>
{robots}<meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN}/{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{DOMAIN}/{path}">
<meta property="og:image" content="{DOMAIN}/assets/og-image.jpg">
<meta name="theme-color" content="#000000">
<link rel="icon" type="image/png" href="favicon.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="assets/style.css?v={ASSET_V}">
{ORG_JSONLD if page_name == "index" else ""}"""


def parse(text):
    meta = dict(re.findall(r"^<!--\s*(\w+):\s*(.*?)\s*-->\s*$", text, flags=re.M))
    body = re.sub(r"^(<!--\s*\w+:.*?-->\s*\n)+", "", text)
    return meta, body


def render(page_name, text, preview):
    meta, body = parse(text)
    body = place_marquee(body)
    body = body.replace("{{cta}}", cta_band())
    for k, v in SITE.items():
        body = body.replace("{{" + k + "}}", str(v))
    inner = f"""{header(meta.get("nav", ""))}
<main id="main">
{body}
</main>
{footer()}
{whatsapp_button() if page_name != "404" else ""}
<script src="assets/main.js?v={ASSET_V}" defer></script>"""
    h = head(meta, page_name)
    if not preview:
        h = gtm_head() + ga_head() + h
    if page_name == "404" and not preview:
        h = '<base href="/">\n' + h  # so links work from any missing URL
    if preview and page_name == "index":
        # The preview host adds its own <html>/<head>/<body> to the main page.
        return f"{h}\n{inner}\n"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{h}
</head>
<body>
{"" if preview else gtm_body()}{inner}
</body>
</html>
"""


def main():
    preview = "--preview" in sys.argv
    out = ROOT / ("preview" if preview else "site")
    out.mkdir(exist_ok=True)
    names = []
    for f in sorted(PAGES.glob("*.html")):
        (out / f.name).write_text(render(f.stem, f.read_text(), preview))
        names.append(f.stem)
    if not preview:
        urls = "\n".join(
            f"  <url><loc>{DOMAIN}/{'' if n == 'index' else n + '.html'}</loc></url>"
            for n in names if n not in ("404", "free-audit", "case-studies") and not n.startswith("thank-you"))
        (out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    print(f"Built {len(names)} pages into {out.name}/")


if __name__ == "__main__":
    main()
