#!/usr/bin/env python3
"""Static site generator for axebelk.com  (run:  python3 tools/build.py)

index.html is the hand-edited source. This script regenerates, idempotently:
  * the static app grid + filters inside index.html   (<!--APPS:START--> ... <!--APPS:END-->)
  * the JSON-LD graph inside index.html               (<!--SCHEMA:START--> ... <!--SCHEMA:END-->)
  * /apps/index.html and /apps/<slug>/index.html      (data: tools/apps_data.json, from tools/scrape_play.py)
  * /privacy/index.html, /sitemap.xml, /robots.txt, /llms.txt, /assets/site.css
"""
import json, re, html, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://axebelk.com"
PHONE_E164 = "+918300930050"
TODAY = datetime.date.today().isoformat()
esc = lambda s: html.escape(s or "", quote=True)
read = lambda p: open(os.path.join(ROOT, p), encoding="utf8").read()


def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf8").write(s)


APPS = json.load(open(os.path.join(ROOT, "tools/apps_data.json"), encoding="utf8"))
INDEX = read("index.html")
play = lambda pid: f"https://play.google.com/store/apps/details?id={pid}&amp;utm_source=axebelk_landing"
play_raw = lambda pid: f"https://play.google.com/store/apps/details?id={pid}"
CATS = []
for a in APPS:
    if a["cat"] not in CATS:
        CATS.append(a["cat"])

# ---------------------------------------------------------------- shared pieces pulled from index.html
style_block = re.search(r"<style>(.*?)</style>", INDEX, re.S).group(1)
nav_html = re.search(r"<nav>.*?</nav>", INDEX, re.S).group(0)
footer_html = re.search(r"<footer>.*?</footer>", INDEX, re.S).group(0)
mbar_html = re.search(r'<div class="mbar">.*?</div>', INDEX, re.S).group(0)
rel = lambda h: re.sub(r'href="#', 'href="/#', h)
nav_html, footer_html, mbar_html = rel(nav_html), rel(footer_html), rel(mbar_html)
nav_html = nav_html.replace('<a href="#" class="logo">', '<a href="/" class="logo">').replace('href="/#"', 'href="/"')
footer_html = footer_html.replace('href="/#"', 'href="/"')
nav_html = nav_html.replace('<a href="/#apps">Mobile Apps</a>', '<a href="/apps/">Mobile Apps</a>')

EXTRA_CSS = """
.page{padding:44px 0 80px}
.crumbs{font-size:13.5px;color:var(--muted);margin-bottom:22px}.crumbs a{color:inherit;text-decoration:underline}
.app-hero{display:flex;gap:24px;align-items:center;flex-wrap:wrap;margin-bottom:28px}
.app-hero img{width:104px;height:104px;border-radius:26px;box-shadow:var(--shadow);background:#222}
.app-hero h1{font-size:clamp(28px,4.5vw,44px);margin:0 0 8px}
.app-hero p{color:var(--muted);font-size:17px;max-width:640px}
.tags{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 0}
.tag-pill{font-size:12.5px;font-weight:700;padding:5px 12px;border-radius:999px;background:rgba(109,93,252,.12);border:1px solid rgba(109,93,252,.3);color:var(--text)}
.cta-row{display:flex;gap:12px;flex-wrap:wrap;margin:26px 0 8px}
.shots{display:flex;gap:16px;overflow-x:auto;padding:6px 2px 18px;margin:28px 0;scroll-snap-type:x mandatory}
.shots img{height:420px;width:auto;border-radius:20px;border:1px solid var(--line);box-shadow:var(--shadow);scroll-snap-align:start;flex:none;background:#111}
.prose{max-width:760px}.prose h2{font-size:26px;margin:34px 0 12px}.prose h3{font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:26px 0 10px}
.prose p{color:var(--text);opacity:.92;margin:0 0 14px;font-size:16.5px}.prose ul{margin:0 0 14px 4px;padding-left:20px}.prose li{margin:6px 0;font-size:16px}
.related{margin-top:56px}.related h2{font-size:26px;margin-bottom:18px}
.biz-cta{margin-top:56px;padding:32px;border-radius:24px;background:var(--card);border:1px solid var(--line);display:flex;gap:24px;justify-content:space-between;align-items:center;flex-wrap:wrap}
.biz-cta h3{font-size:22px;margin-bottom:6px}.biz-cta p{color:var(--muted);max-width:560px}
.cat-h{font-size:22px;margin:40px 0 16px}
.app h4 a{color:inherit}.app h4 a:hover{text-decoration:underline}.app[hidden]{display:none}
.legal h2{font-size:22px;margin:30px 0 10px}.legal p,.legal li{color:var(--text);opacity:.92}
.tbl{overflow-x:auto}.legal table{min-width:560px;border-collapse:collapse;margin:10px 0 20px;width:100%;font-size:15px}.legal td,.legal th{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
"""
write("assets/site.css", style_block.strip() + "\n" + EXTRA_CSS)

FONT_CSS = """@font-face{font-family:'Plus Jakarta Sans';font-style:normal;font-weight:400 800;font-display:swap;src:url(/assets/fonts/plus-jakarta-sans-latin-ext.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Plus Jakarta Sans';font-style:normal;font-weight:400 800;font-display:swap;src:url(/assets/fonts/plus-jakarta-sans-latin.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}"""

THEME_BOOT = "<script>(function(){var t=localStorage.getItem('theme')||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');document.documentElement.dataset.theme=t;})();</script>"
THEME_JS = """<script>
(function(){var m=document.querySelector('meta[name=theme-color]');function ap(t){document.documentElement.dataset.theme=t;if(m)m.content=t==='light'?'#f7f8fc':'#0b1020';}
ap(document.documentElement.dataset.theme);var b=document.getElementById('themeBtn');if(b)b.onclick=function(){var t=document.documentElement.dataset.theme==='light'?'dark':'light';localStorage.setItem('theme',t);ap(t);};
var y=document.getElementById('yr');if(y)y.textContent=new Date().getFullYear();})();
</script>"""


def head(title, desc, path, extra_ld="", og_image=f"{SITE}/assets/og-image.png"):
    url = f"{SITE}{path}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<meta name="theme-color" content="#0b1020" />
{THEME_BOOT}
<link rel="canonical" href="{url}" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Axebelk Technologies" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:url" content="{url}" />
<meta property="og:image" content="{og_image}" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%236d5dfc'/><text x='32' y='44' font-family='Arial' font-weight='800' font-size='34' text-anchor='middle' fill='white'>A</text></svg>" />
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin />
<style>{FONT_CSS}</style>
<link rel="stylesheet" href="/assets/site.css" />
{extra_ld}
</head>
<body>
"""


TAIL = f"""
{THEME_JS}
<script src="/assets/consent.js" defer></script>
</body>
</html>
"""
ld = lambda obj: '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def render_desc(text):
    out, blocks = [], [b for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    for b in blocks:
        lines = [l.strip() for l in b.split("\n") if l.strip()]
        if len(lines) == 1 and lines[0].isupper() and len(lines[0]) < 70:
            out.append(f"<h3>{esc(lines[0].title())}</h3>")
        elif all(l.startswith(("•", "-", "*")) for l in lines):
            out.append("<ul>" + "".join(f"<li>{esc(l.lstrip('•-* ').strip())}</li>" for l in lines) + "</ul>")
        else:
            # heading line followed by bullets in one block
            head_lines = []
            while lines and not lines[0].startswith(("•", "-", "*")):
                head_lines.append(lines.pop(0))
            if head_lines:
                first = " ".join(head_lines)
                if first.isupper() and len(first) < 70:
                    out.append(f"<h3>{esc(first.title())}</h3>")
                else:
                    out.append(f"<p>{esc(first)}</p>")
            if lines:
                out.append("<ul>" + "".join(f"<li>{esc(l.lstrip('•-* ').strip())}</li>" for l in lines) + "</ul>")
    return "\n".join(out)


def card(a, hidden_attr=""):
    badge = f'<span class="hot">🔥 {esc(a["hot"])}</span>' if a["hot"] else ""
    return (f'<article class="app" data-cat="{esc(a["cat"])}">'
            f'<img src="/assets/icons/{a["id"]}.webp" alt="{esc(a["name"])} icon" loading="lazy" width="60" height="60">'
            f'<div><h4><a href="/apps/{a["slug"]}/">{esc(a["name"])}</a></h4><p>{esc(a["short"])}</p>'
            f'<div class="meta"><a class="get" href="{play(a["id"])}" target="_blank" rel="noopener">Get it on Google Play →</a>{badge}</div></div></article>')


# ---------------------------------------------------------------- 1) index: static grid + filters
grid_html = (
    '<div class="filters" id="filters">'
    + "".join(f'<button class="{"on" if i == 0 else ""}" data-c="{esc(c)}">{esc(c)}</button>' for i, c in enumerate(["All"] + CATS))
    + "</div>\n    <div class=\"apps\" id=\"appGrid\">\n      " + "\n      ".join(card(a) for a in APPS) + "\n    </div>"
)
INDEX = re.sub(r"<!--APPS:START-->.*?<!--APPS:END-->", lambda m: f"<!--APPS:START-->\n    {grid_html}\n    <!--APPS:END-->", INDEX, flags=re.S)

# ---------------------------------------------------------------- 2) index: JSON-LD graph
faq = []
for q, a in re.findall(r"<details[^>]*><summary>(.*?)</summary><p>(.*?)</p></details>", INDEX, re.S):
    faq.append({"@type": "Question", "name": html.unescape(re.sub(r"<[^>]+>", "", q)).strip(),
                "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", a)).strip()}})
ORG = {"@id": f"{SITE}/#org"}
graph = [
    {"@type": ["Organization", "ProfessionalService"], "@id": f"{SITE}/#org", "name": "Axebelk Technologies", "url": f"{SITE}/",
     "logo": f"{SITE}/assets/logo.png", "image": f"{SITE}/assets/og-image.png",
     "email": "axebelk@gmail.com", "telephone": "+91-8300930050",
     "address": {"@type": "PostalAddress", "addressLocality": "Kangayam", "addressRegion": "Tamil Nadu", "addressCountry": "IN"},
     "areaServed": [{"@type": "Country", "name": "India"}, {"@type": "State", "name": "Tamil Nadu"}],
     "contactPoint": {"@type": "ContactPoint", "telephone": "+91-8300930050", "contactType": "sales", "availableLanguage": ["English", "Tamil"]},
     "sameAs": ["https://axebelk.com", "https://www.facebook.com/axebelktech", "https://drivingschoolcrm.site", "https://play.google.com/store/apps/developer?id=Axebelk+Apps"]},
    {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Axebelk Apps", "inLanguage": "en-IN", "publisher": ORG},
    {"@type": "SoftwareApplication", "@id": f"{SITE}/#drivingschoolcrm", "name": "Driving School CRM", "alternateName": "DrivingSchoolCRM", "applicationCategory": "BusinessApplication",
     "operatingSystem": "Android, Web", "description": "Android app and web app for Indian driving schools and RTO agents: students, LLR and licence dates, RC, FC, insurance, PUC and permit renewals, fees, leads and WhatsApp reminders.",
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR", "description": "Free plan; paid Pro and Business plans"},
     "provider": ORG, "url": "https://drivingschoolcrm.site/", "sameAs": ["https://drivingschoolcrm.site/", "https://play.google.com/store/apps/details?id=com.driveoffice.app"]},
    {"@type": "SoftwareApplication", "@id": f"{SITE}/#infinierp", "name": "InfiniERP", "applicationCategory": "BusinessApplication",
     "operatingSystem": "Web", "description": "GST billing, inventory, purchases and reports for Indian businesses.", "provider": ORG, "url": f"{SITE}/#erp"},
    {"@type": "SoftwareApplication", "@id": f"{SITE}/#gympro", "name": "GymPro", "applicationCategory": "BusinessApplication",
     "operatingSystem": "Web, Android, iOS", "description": "Gym management dashboard with a branded member mobile app.", "provider": ORG, "url": f"{SITE}/#gym"},
    {"@type": "SoftwareApplication", "@id": f"{SITE}/#matrimony", "name": "Tamil Matrimony Platform", "applicationCategory": "SocialNetworkingApplication",
     "operatingSystem": "Web, Android, iOS", "description": "Ready-made matrimony website and mobile app for marriage bureaus and community associations.", "provider": ORG, "url": f"{SITE}/#matrimony"},
    {"@type": "Service", "@id": f"{SITE}/#custom-apps", "name": "Custom Mobile App Development", "serviceType": "Mobile app development",
     "provider": ORG, "areaServed": {"@type": "Country", "name": "India"}, "url": f"{SITE}/#services"},
    {"@type": "ItemList", "@id": f"{SITE}/#applist", "name": "Axebelk Android apps",
     "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": a["name"], "url": f"{SITE}/apps/{a['slug']}/"} for i, a in enumerate(APPS)]},
    {"@type": "FAQPage", "@id": f"{SITE}/#faq", "mainEntity": faq},
]
schema = ld({"@context": "https://schema.org", "@graph": graph})
INDEX = re.sub(r"<!--SCHEMA:START-->.*?<!--SCHEMA:END-->", lambda m: f"<!--SCHEMA:START-->\n{schema}\n<!--SCHEMA:END-->", INDEX, flags=re.S)
write("index.html", INDEX)

# ---------------------------------------------------------------- 3) app pages
def related(a, n=3):
    same = [x for x in APPS if x["cat"] == a["cat"] and x["id"] != a["id"]]
    rest = [x for x in APPS if x["cat"] != a["cat"] and x["id"] != a["id"]]
    return (same + rest)[:n]


WA = "https://wa.me/918300930050?text=" + "Hi%20Axebelk%2C%20I%27d%20like%20a%20custom%20app%20for%20my%20business."
for a in APPS:
    title = f"{a['name']} – Android App | Axebelk"
    desc = f"{a['short']} Free to download on Google Play from Axebelk."
    path = f"/apps/{a['slug']}/"
    app_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "SoftwareApplication", "name": a["name"], "description": a["short"], "operatingSystem": "Android",
         "applicationCategory": a.get("playCategory") and {"FINANCE": "FinanceApplication", "PRODUCTIVITY": "BusinessApplication", "TOOLS": "UtilitiesApplication", "LIFESTYLE": "LifestyleApplication", "HEALTH_AND_FITNESS": "HealthApplication", "PUZZLE": "GameApplication", "WORD": "GameApplication", "BUSINESS": "BusinessApplication"}.get(a["playCategory"], "MobileApplication") or "MobileApplication",
         "image": f"{SITE}/assets/icons/{a['id']}.webp", "url": f"{SITE}{path}", "downloadUrl": play_raw(a["id"]), "installUrl": play_raw(a["id"]),
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}, "author": ORG, "publisher": ORG,
         "screenshot": [f"{SITE}/assets/shots/{s}" for s in a["shots"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Apps", "item": f"{SITE}/apps/"},
            {"@type": "ListItem", "position": 3, "name": a["name"], "item": f"{SITE}{path}"}]}]}
    # Organization stub so @id resolves
    app_ld["@graph"].append({"@type": "Organization", "@id": f"{SITE}/#org", "name": "Axebelk Technologies", "url": f"{SITE}/"})
    shots = "".join(f'<img src="/assets/shots/{s}" alt="{esc(a["name"])} screenshot {i+1}" width="236" height="420" loading="lazy">' for i, s in enumerate(a["shots"]))
    rel_cards = "".join(card(r) for r in related(a))
    body = f"""{nav_html}
<main class="page"><div class="wrap">
  <div class="crumbs" role="navigation" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/apps/">Apps</a> › {esc(a['name'])}</div>
  <div class="app-hero">
    <img src="/assets/icons/{a['id']}.webp" alt="{esc(a['name'])} icon" width="104" height="104">
    <div><h1>{esc(a['name'])}</h1><p>{esc(a['short'])}</p>
      <div class="tags"><span class="tag-pill">{esc(a['cat'])}</span><span class="tag-pill">Android</span><span class="tag-pill">Free to download</span>{('<span class="tag-pill">🔥 ' + esc(a['hot']) + '</span>') if a['hot'] else ''}</div></div>
  </div>
  <div class="cta-row"><a class="btn btn-primary" href="{play(a['id'])}" target="_blank" rel="noopener">Get it on Google Play →</a>{('<a class="btn btn-ghost" href="https://drivingschoolcrm.site/">Official website &amp; web app</a>' if a['id']=='com.driveoffice.app' else '')}<a class="btn btn-ghost" href="/apps/">All Axebelk apps</a></div>
  {('<div class="shots" aria-label="App screenshots">' + shots + '</div>') if shots else ''}
  <div class="prose"><h2>About {esc(a['name'].split(':')[0].split(' - ')[0])}</h2>
{render_desc(a['description'])}
  </div>
  <section class="related"><h2>More apps from Axebelk</h2><div class="apps">{rel_cards}</div></section>
  <div class="biz-cta"><div><h3>Need a custom app for your business?</h3><p>We designed, built and published this app — and 13 more. Let's build yours: Android, iOS, GST billing, CRMs and SaaS.</p></div>
    <div class="cta-row" style="margin:0"><a class="btn btn-primary" href="/#contact">Get a free quote</a><a class="btn btn-wa" href="{WA}" target="_blank" rel="noopener">WhatsApp us</a></div></div>
</div></main>
{footer_html}
{mbar_html}
"""
    write(f"apps{path[5:]}index.html", head(title, desc, path, ld(app_ld)) + body + TAIL)

# ---------------------------------------------------------------- 4) apps hub
sections = ""
for c in CATS:
    sections += f'<h2 class="cat-h">{esc(c)}</h2><div class="apps">' + "".join(card(a) for a in APPS if a["cat"] == c) + "</div>"
hub_ld = ld({"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "name": "Axebelk Android apps", "url": f"{SITE}/apps/", "isPartOf": {"@id": f"{SITE}/#website"}},
    {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": a["name"], "url": f"{SITE}/apps/{a['slug']}/"} for i, a in enumerate(APPS)]},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"}, {"@type": "ListItem", "position": 2, "name": "Apps", "item": f"{SITE}/apps/"}]}]})
hub = head("Free Android Apps by Axebelk | Milk, Chit Fund, Gold Rate",
           "14 free Android apps by Axebelk: milk tracker and calculator, chit fund calculator, gold rate, land area converter, vehicle document reminder and more.",
           "/apps/", hub_ld) + f"""{nav_html}
<main class="page"><div class="wrap">
  <div class="crumbs" role="navigation" aria-label="Breadcrumb"><a href="/">Home</a> › Apps</div>
  <h1 style="font-size:clamp(30px,5vw,48px);margin-bottom:12px">Axebelk Android apps</h1>
  <p class="lead">14 apps on Google Play for dairy farmers, families, traders and small businesses — made in Tamil Nadu, free to download.</p>
  {sections}
  <div class="biz-cta"><div><h3>Want your own app?</h3><p>We build custom Android &amp; iOS apps, GST billing software and business platforms.</p></div>
    <div class="cta-row" style="margin:0"><a class="btn btn-primary" href="/#contact">Get a free quote</a></div></div>
</div></main>
{footer_html}
{mbar_html}
""" + TAIL
write("apps/index.html", hub)

# ---------------------------------------------------------------- 5) privacy policy
priv = head("Privacy Policy | Axebelk Technologies",
            "How Axebelk Technologies collects, uses and protects your information on axebelk.com, including enquiry forms, WhatsApp and the optional Meta Pixel.",
            "/privacy/") + f"""{nav_html}
<main class="page"><div class="wrap legal prose">
  <div class="crumbs" role="navigation" aria-label="Breadcrumb"><a href="/">Home</a> › Privacy policy</div>
  <h1 style="font-size:clamp(30px,5vw,44px)">Privacy Policy</h1>
  <p><em>Last updated: {TODAY}</em></p>
  <p>This policy explains how <b>Axebelk Technologies</b> (Kangayam, Tamil Nadu, India — "we", "us") handles information on <b>axebelk.com</b>. We keep it deliberately short and plain.</p>
  <h2>1. What we collect</h2>
  <div class="tbl"><table><tr><th>When</th><th>What</th><th>Why</th></tr>
  <tr><td>You send an enquiry through our form</td><td>Name, phone / WhatsApp number, optional email, the product you are interested in, and your message</td><td>To reply to you and send a quote or demo. Legal basis: your consent / request.</td></tr>
  <tr><td>You message or call us on WhatsApp / phone</td><td>Your number and the messages you send</td><td>To respond to your request (handled in WhatsApp under WhatsApp's own terms)</td></tr>
  <tr><td>You press <b>Accept</b> on the cookie banner</td><td>Anonymous visit and click events (page view, enquiry sent, WhatsApp / call tap) via the Meta Pixel</td><td>To measure which advertising brings enquiries. Not loaded unless you accept.</td></tr></table></div>
  <h2>2. What we do <u>not</u> do</h2>
  <ul><li>We do not sell your information.</li><li>We do not send your name, phone number or message to Meta — only the product category you chose and the type of action.</li><li>The site has no accounts, no payments and no other third-party trackers.</li></ul>
  <h2>3. Who processes it for us</h2>
  <ul><li><b>Google</b> (Google Sheets, Apps Script and Gmail) — stores your enquiry and emails us an alert.</li><li><b>Meta Platforms</b> — only if you accept cookies (Meta Pixel).</li><li><b>GitHub Pages / Fastly</b> — hosts this website and sees normal technical logs (IP address, browser).</li><li><b>Google Play</b> — when you tap "Get it on Google Play", you leave this site and Google's policies apply.</li></ul>
  <h2>4. Cookies &amp; your choice</h2>
  <p>We remember your cookie choice and your light/dark theme in your browser's local storage. The Meta Pixel loads <b>only after you press Accept</b>. You can change your mind anytime: <a href="#" data-consent-open>Cookie settings</a>.</p>
  <h2>5. How long we keep it</h2>
  <p>Enquiries are kept for as long as needed to follow up and for up to 24 months afterwards, then deleted — or earlier if you ask.</p>
  <h2>6. Your rights</h2>
  <p>Under India's Digital Personal Data Protection Act, 2023 (and similar laws elsewhere) you can ask us to access, correct or delete your information, or withdraw consent. Email <a href="mailto:axebelk@gmail.com">axebelk@gmail.com</a> or call / WhatsApp <a href="tel:{PHONE_E164}">+91-8300930050</a> and we will respond within a reasonable time.</p>
  <h2>7. Children</h2>
  <p>This website is aimed at businesses and adults and does not knowingly collect information from children.</p>
  <h2>8. Our apps on Google Play</h2>
  <p>Each mobile app has its own privacy and data-safety information on its Google Play listing.</p>
  <h2>9. Changes</h2>
  <p>If we change this policy we will update the date above.</p>
</div></main>
{footer_html}
{mbar_html}
""" + TAIL
write("privacy/index.html", priv)

# ---------------------------------------------------------------- 5b) legacy WordPress privacy pages
# Google Play data-safety forms for older apps still point at these exact URLs
# (https://axebelk.com/privacy-policy-for-<app>/), so keep them live at the same paths.
LEGACY = json.load(open(os.path.join(ROOT, "legacy/wp_privacy_pages.json"), encoding="utf8"))
def clean_wp(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S | re.I)
    h = re.sub(r"\s(style|class|id|data-[a-z-]+)=\"[^\"]*\"", "", h, flags=re.I)
    h = re.sub(r"\[/?[a-z_]+[^\]]*\]", "", h)          # leftover shortcodes
    h = re.sub(r"<p>\s*(&nbsp;|\s)*</p>", "", h)         # empty paragraphs
    return h.strip()
LEGACY_URLS = []
for pg in LEGACY:
    slug = pg["slug"]
    body = clean_wp(pg["content"])
    text = html.unescape(re.sub(r"<[^>]+>", " ", body)); text = re.sub(r"\s+", " ", text).strip()
    desc = (text[:150].rsplit(" ", 1)[0] + "…") if len(text) > 150 else text
    ttl = pg["title"] if "Privacy" in pg["title"] else "Privacy Policy"
    page = head(f"{ttl} | Axebelk", desc or "Privacy policy for an Axebelk app.", f"/{slug}/") + f"""{nav_html}
<main class="page"><div class="wrap legal prose">
  <div class="crumbs" role="navigation" aria-label="Breadcrumb"><a href="/">Home</a> › Privacy policy</div>
  <h1 style="font-size:clamp(28px,4.5vw,40px)">{esc(pg['title'])}</h1>
  {body}
  <p style="margin-top:28px"><em>Publisher: Axebelk Technologies, Kangayam, Tamil Nadu, India. Contact: <a href="mailto:axebelk@gmail.com">axebelk@gmail.com</a>. To request deletion of your data or account, email us from the address you used in the app.</em></p>
</div></main>
{footer_html}
{mbar_html}
""" + TAIL
    write(f"{slug}/index.html", page)
    LEGACY_URLS.append((f"/{slug}/", "0.3"))

# ---------------------------------------------------------------- 6) sitemap / robots / llms
urls = [("/", "1.0"), ("/apps/", "0.9")] + [(f"/apps/{a['slug']}/", "0.8") for a in APPS] + [("/privacy/", "0.3")] + LEGACY_URLS
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n" for u, p in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
llms = f"""# Axebelk Technologies

> Mobile apps, GST billing ERP, gym management and matrimony platforms, and custom mobile app development — made in Kangayam, Tamil Nadu, India. 14 free Android apps on Google Play.

Contact: axebelk@gmail.com · Phone / WhatsApp: +91-8300930050 · Website: {SITE}/

## Products & services
- [Driving School CRM](https://drivingschoolcrm.site/): Android app and web app for driving schools and RTO agents: students, LLR and licence dates, RC/FC/insurance/PUC/permit renewals, fees, leads and automatic WhatsApp reminders. Free plan.
- [InfiniERP]({SITE}/#erp): cloud GST invoicing, inventory, purchases and reports (CGST/SGST/IGST) for Indian SMEs.
- [GymPro]({SITE}/#gym): gym management dashboard plus a branded member mobile app.
- [Tamil Matrimony Platform]({SITE}/#matrimony): ready-made matrimony website and app for marriage bureaus and community associations.
- [Custom mobile app development]({SITE}/#services): Android and iOS apps, business software and SaaS, published on Google Play.

## Android apps
""" + "\n".join(f"- [{a['name']}]({SITE}/apps/{a['slug']}/): {a['short']}" for a in APPS) + f"""

## FAQ
""" + "\n".join(f"- {q['name']} {q['acceptedAnswer']['text']}" for q in faq) + f"""

## Other
- [All apps]({SITE}/apps/)
- [Privacy policy]({SITE}/privacy/)
"""
write("llms.txt", llms)
print(f"built: index + hub + {len(APPS)} app pages + privacy + sitemap ({len(urls)} urls) + robots + llms; FAQ items: {len(faq)}")
