#!/usr/bin/env python3
"""Build one lead site into _site/.

Guides are published only when their date is on or before today in Singapore
time, so the daily scheduled build releases them on their date. Unreleased
guides are not written anywhere in the output.

  python3 build.py                     normal build
  python3 build.py --all               include future-dated guides (local preview only)
  python3 build.py --today 2026-12-20  build as if it were that date

This file is shared by every site. Edit it in lead-sites/engine/ and run
lead-sites/sync-engine.sh, never in a site folder.
"""
import datetime as dt
import html
import json
import math
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
SGT = dt.timezone(dt.timedelta(hours=8))
PH = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def load(rel):
    return json.loads(read(rel))


def esc(s):
    return html.escape(str(s), quote=True)


SITE = load("site.json")
BASE = SITE["url"].rstrip("/")

ARGS = sys.argv[1:]
SHOW_ALL = "--all" in ARGS
TODAY = dt.datetime.now(SGT).date()
if "--today" in ARGS:
    TODAY = dt.date.fromisoformat(ARGS[ARGS.index("--today") + 1])


# ---------------------------------------------------------------- helpers

def wa(msg=""):
    """wa.me link whose pre-filled text names the site, so Dan can tell leads apart."""
    text = f"Hi {SITE['brand']}, {msg}".strip()
    return f"https://wa.me/{SITE['wa']}?text={quote(text, safe='')}"


def render(tpl, ctx):
    """Single pass {{key}} replacement. {{wa:message}} makes a WhatsApp link."""
    def sub(m):
        key = m.group(1)
        if key.startswith("wa:"):
            return esc(wa(key[3:].strip()))
        if key.startswith("guide:"):
            # {{guide:slug|text}} links only once that guide is live; plain text before
            slug, _, text = key[6:].partition("|")
            slug = slug.strip()
            if slug not in ALL_SLUGS:
                raise KeyError(f"guide link to unknown slug {slug}")
            if slug in LIVE_SLUGS:
                return f'<a href="/guides/{slug}/">{esc(text.strip())}</a>'
            return esc(text.strip())
        if key not in ctx:
            raise KeyError(f"placeholder {{{{{key}}}}} has no value")
        return str(ctx[key])
    return PH.sub(sub, tpl)


def hdate(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def jsonld(obj):
    # json.dumps, never string templates: an HTML comment or marker inside
    # JSON-LD becomes part of the value and silently breaks the field.
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


ICONS = {
    "wa": '<svg class="i i-wa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.42-.08-.12-.28-.2-.57-.34zM12.05 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26C2.16 6.45 6.6 2.02 12.05 2.02c2.64 0 5.12 1.03 6.99 2.9a9.82 9.82 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88zm8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.16-3.48-8.41z"/></svg>',
    "arrow": '<svg class="i i-arrow" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "plus": '<svg class="i i-toggle i-plus" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path class="v" d="M12 5v14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "chevron": '<svg class="i i-toggle i-chevron" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "menu": '<svg class="i i-menu" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="l1" d="M4 7h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path class="l2" d="M4 17h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "check": '<svg class="i i-check" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

COMMON = {
    "brand": SITE["brand"],
    "domain": SITE["domain"],
    "year": str(TODAY.year),
    **{f"icon_{k}": v for k, v in ICONS.items()},
}


def faq_items(items):
    icon = ICONS[SITE.get("faq_icon", "plus")]
    rows = []
    for q, a in items:
        rows.append(
            f'<details class="faq-item"><summary><span class="faq-q">{esc(q)}</span>{icon}</summary>'
            f'<div class="faq-a"><div><p>{esc(a)}</p></div></div></details>'
        )
    return "\n".join(rows)


def faq_schema(items):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ],
    }


ORG = {"@type": "Organization", "@id": f"{BASE}/#org", "name": SITE["brand"], "url": f"{BASE}/",
       "logo": f"{BASE}/favicon.svg"}
WEBSITE = {"@type": "WebSite", "@id": f"{BASE}/#website", "name": SITE["brand"], "url": f"{BASE}/",
           "inLanguage": "en-SG", "publisher": {"@id": f"{BASE}/#org"}}


def ga_snippet():
    gid = SITE.get("ga4", "").strip()
    if not gid:
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={esc(gid)}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}"
            f"gtag('js',new Date());gtag('config','{esc(gid)}');</script>")


# ---------------------------------------------------------------- guides

ALL_GUIDES = load("guides.json")
GUIDES = sorted(
    [g for g in ALL_GUIDES if SHOW_ALL or dt.date.fromisoformat(g["date"]) <= TODAY],
    key=lambda g: g["date"], reverse=True,
)
LIVE_SLUGS = {g["slug"] for g in GUIDES}
ALL_SLUGS = {g["slug"] for g in ALL_GUIDES}
CARD = read("partials/guide-card.html")


def guide_img(g):
    """Guide photo set, built by images.py into assets/img/<slug>-{800,1600}.webp and -og.jpg."""
    if (ROOT / "assets" / "img" / f"{g['slug']}-800.webp").exists():
        return f"/assets/img/{g['slug']}"
    return None


def picture(base, alt, cls, sizes, *, w=1600, h=1067, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img class="{cls}" src="{base}-1600.webp" srcset="{base}-800.webp 800w, {base}-1600.webp 1600w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{esc(alt)}" decoding="async" {load}>')


def card(g):
    img = guide_img(g)
    media = (f'<span class="card-media">{picture(img, "", "card-img", "(max-width: 960px) 100vw, 400px", w=800, h=533)}</span>'
             if img else "")
    return render(CARD, {
        **COMMON,
        "card_img": media,
        "url": f"/guides/{g['slug']}/",
        "title": esc(g["title"]),
        "desc": esc(g["description"]),
        "category": esc(g["category"]),
        "date": g["modified"],
        "date_h": hdate(g["modified"]),
    })


def cards(gs):
    if not gs:
        return f'<p class="empty">{esc(SITE.get("guides_empty", "New guides are on the way. Check back soon."))}</p>'
    return "\n".join(card(g) for g in gs)


# ---------------------------------------------------------------- page shell

BASE_TPL = read("templates/base.html")
HEADER = read("partials/header.html")
FOOTER = read("partials/footer.html")
FAB = ('<a class="fab" href="{{wa:' + SITE["fab_msg"] + '}}" aria-label="Message {{brand}} on WhatsApp">'
       '{{icon_wa}}<span>' + esc(SITE["fab_label"]) + '</span></a>')
WA_A = re.compile(r'<a (?![^>]*target=)([^>]*href="https://wa\.me/)')
PAGES = []  # (path, lastmod) for the sitemap


def write(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def page(path, *, title, description, main, graph, og_type="website", robots="index,follow",
         body_class="", lastmod=None, in_sitemap=True, og_image=None):
    og_image = og_image or SITE.get("og_image")
    ctx = {
        "og_image": (f'<meta property="og:image" content="{BASE}{og_image}">\n'
                     f'<meta name="twitter:card" content="summary_large_image">') if og_image else "",
        **COMMON,
        "title": esc(title),
        "description": esc(description),
        "canonical": f"{BASE}{path}",
        "robots": robots,
        "og_type": og_type,
        "theme_color": SITE["theme_color"],
        "fonts": esc(SITE["fonts"]),
        "v": TODAY.strftime("%Y%m%d"),
        "jsonld": jsonld({"@context": "https://schema.org", "@graph": graph}),
        "ga": ga_snippet(),
        "body_class": body_class,
        "header": render(HEADER, COMMON),
        "footer": render(FOOTER, COMMON),
        "fab": render(FAB, COMMON),
        "main": main,
    }
    out = render(BASE_TPL, ctx)
    out = WA_A.sub(r'<a target="_blank" rel="noopener" \1', out)
    write(path.lstrip("/") + ("index.html" if path.endswith("/") else ""), out)
    if in_sitemap:
        PAGES.append((path, lastmod or TODAY.isoformat()))


# ---------------------------------------------------------------- build

def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    # static files
    shutil.copytree(ROOT / "assets", OUT / "assets", ignore=shutil.ignore_patterns("favicon.svg"))
    shutil.copy(ROOT / "assets" / "favicon.svg", OUT / "favicon.svg")
    write("CNAME", SITE["domain"] + "\n")
    write(".nojekyll", "")
    if SITE.get("indexnow_key"):  # IndexNow key file, verified by Bing at https://<domain>/<key>.txt
        write(SITE["indexnow_key"] + ".txt", SITE["indexnow_key"])

    home = SITE["home"]
    latest = GUIDES[: SITE.get("home_guides", 3)]
    main = render(read("home.html"), {**COMMON, "latest_guides": cards(latest),
                                      "faq_items": faq_items(SITE["faq"])})
    page("/", title=home["title"], description=home["description"], main=main,
         graph=[ORG, WEBSITE, faq_schema(SITE["faq"])], body_class="page-home")

    # guide pages
    gtpl = read("templates/guide.html")
    for g in GUIDES:
        body = render(read(f"content/guides/{g['slug']}.html"), COMMON)
        words = len(re.sub(r"<[^>]+>", " ", body).split())
        url = f"/guides/{g['slug']}/"
        others = [o for o in GUIDES if o is not g][:2]
        img = guide_img(g)
        photo = (f'<figure class="guide-photo">{picture(img, g.get("image_alt", ""), "guide-img", "(max-width: 1040px) 100vw, 960px", eager=True)}</figure>'
                 if img else "")
        main = render(gtpl, {
            **COMMON,
            "guide_photo": photo,
            "title": esc(g["title"]),
            "lead": esc(g["lead"]),
            "modified": g["modified"],
            "modified_h": hdate(g["modified"]),
            "read_min": max(2, math.ceil(words / 220)),
            "body": body,
            "faq_heading": esc(SITE.get("guide_faq_heading", "Common questions")),
            "faq_items": faq_items(g["faq"]),
            "cta_title": esc(SITE["guide_cta"]["title"]),
            "cta_text": esc(SITE["guide_cta"]["text"]),
            "cta_href": esc(wa(g["wa_msg"])),
            "cta_label": esc(SITE["guide_cta"]["label"]),
            "related_heading": esc(SITE.get("related_heading", "More guides")),
            "related": cards(others),
            "related_class": "" if others else " is-empty",
        })
        graph = [
            ORG, WEBSITE,
            {"@type": "Article", "headline": g["title"], "description": g["description"],
             "datePublished": g["date"], "dateModified": g["modified"], "inLanguage": "en-SG",
             "author": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
             "mainEntityOfPage": f"{BASE}{url}",
             **({"image": f"{BASE}{img}-og.jpg"} if img else {})},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
                {"@type": "ListItem", "position": 2, "name": "Guides", "item": f"{BASE}/guides/"},
                {"@type": "ListItem", "position": 3, "name": g["title"], "item": f"{BASE}{url}"},
            ]},
            faq_schema(g["faq"]),
        ]
        page(url, title=g.get("seo_title", g["title"]) + f" | {SITE['brand']}", description=g["description"],
             main=main, graph=graph, og_type="article", body_class="page-guide", lastmod=g["modified"],
             og_image=f"{img}-og.jpg" if img else None)

    # guides index
    gi = SITE["guides_index"]
    main = render(read("templates/guides-index.html"), {**COMMON, "h1": esc(gi["h1"]),
                                                        "intro": esc(gi["intro"]), "cards": cards(GUIDES)})
    page("/guides/", title=gi["title"], description=gi["description"], main=main,
         graph=[ORG, WEBSITE], body_class="page-guides",
         lastmod=GUIDES[0]["modified"] if GUIDES else None)

    # 404
    main = render(read("templates/404.html"), COMMON)
    page("/404.html", title=f"Page not found | {SITE['brand']}", description="This page does not exist.",
         main=main, graph=[ORG], robots="noindex", body_class="page-404", in_sitemap=False)

    # sitemap, robots, llms.txt
    urls = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{m}</lastmod></url>" for p, m in PAGES)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    lines = [f"# {SITE['brand']}", "", f"> {SITE['llms_summary']}", "", "## Guides", ""]
    lines += [f"- [{g['title']}]({BASE}/guides/{g['slug']}/): {g['description']}" for g in GUIDES]
    lines += ["", "## Contact", "", f"- WhatsApp: https://wa.me/{SITE['wa']}", ""]
    write("llms.txt", "\n".join(lines))

    held = len(ALL_GUIDES) - len(GUIDES)
    print(f"{SITE['domain']}: {len(PAGES)} pages, {len(GUIDES)} guides live, {held} held, as of {TODAY}")


if __name__ == "__main__":
    build()
