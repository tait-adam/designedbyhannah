#!/usr/bin/env python3
"""Builds the website into docs/ from the files in content/ and src/.  Run: python3 build.py"""
import datetime, hashlib, json, shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'docs'
load = lambda n: json.loads((ROOT / 'content' / f'{n}.json').read_text('utf8'))
SITE, PROJECTS, IMAGES, ALTS = load('site'), load('projects'), load('images'), load('photo-descriptions')
LANGS = ['en', 'es', 'ca']
UI = {l: load(l) for l in LANGS}
URL, BASE = SITE['url'], SITE['base_path']
YEAR = datetime.date.today().year
e = lambda s: escape(str(s), quote=True)
asset = lambda p: f'{BASE}/assets/{p}'
public = lambda p: f'{URL}/assets/{p}'  # full address on the real domain, for search engines
TODAY = datetime.date.today().isoformat()
DATES_FILE = ROOT / 'content/last-changed.json'  # so the sitemap only reports real changes
DATES = json.loads(DATES_FILE.read_text()) if DATES_FILE.exists() else {}

GRID = '(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw'
BODY = '(min-width: 1024px) min(1200px, 90vw), 100vw'


def path(lang, page=''):
    """'' is the home page; others look like 'about' or 'photo/teal-jungle'."""
    if lang == 'en':
        return f'/{page}'
    return f'/{lang}/{page}'


def svg(inner, cls='icon'):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" class="{cls}" aria-hidden="true">{inner}</svg>')


MAIL = '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>'
INSTA = '<rect width="20" height="20" x="2" y="2" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/>'
FB = '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>'
ARROW = '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>'
CHEVRON = '<path d="m6 9 6 6 6-6"/>'
MENU = '<line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/>'
CLOSE = '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'
CA_FLAG = ('<svg viewBox="0 0 9 6" class="flag-drawn" aria-hidden="true" preserveAspectRatio="none">'
           '<rect width="9" height="6" fill="#FCDD09"/><g fill="#DA121A">' +
           ''.join(f'<rect y="{y}" width="9" height="0.667"/>' for y in (0.667, 2, 3.333, 4.667)) + '</g></svg>')


def flag(l):
    return CA_FLAG if l == 'ca' else f'<span class="flag" aria-hidden="true">{ {"en": "🇬🇧", "es": "🇪🇸"}[l]}</span>'


def srcset(name, fmt):
    return ', '.join(f'{asset(f"img/{name}-{w}.{fmt}")} {w}w' for w in IMAGES[name]['sizes'])


def largest(name):
    return f'img/{name}-{IMAGES[name]["sizes"][-1]}.webp'


def picture(name, alt, sizes, eager=False):
    i = IMAGES[name]
    load_attr = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture><source type="image/avif" srcset="{srcset(name, "avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{srcset(name, "webp")}" sizes="{sizes}">'
            f'<img src="{asset(largest(name))}" width="{i["width"]}" height="{i["height"]}" alt="{e(alt)}" {load_attr} decoding="async"></picture>')


def lang_menu(lang, page):
    items = ''.join(
        f'<a href="{BASE}{path(l, page)}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""}>{flag(l)}<span>{l.upper()}</span></a>' for l in LANGS)
    return (f'<details class="language"><summary aria-label="{e(UI[lang]["language"]["label"])}">{flag(lang)}<span>{lang}</span>{svg(CHEVRON)}</summary>'
            f'<div class="language-options">{items}</div></details>')


def header(lang, page):
    n = UI[lang]['nav']
    links = ''.join(f'<a href="{BASE}{path(lang, p)}"{" aria-current=page" if p == page else ""}>{e(n[key])}</a>'
                    for key, p in (('work', ''), ('about', 'about'), ('contact', 'contact')))
    return f'''<header class="site-header">
<div class="site-header-bar">
<a class="logo" aria-label="{e(n['home'])}" href="{BASE}{path(lang)}"><img src="{asset('img/logo.webp')}" width="500" height="283" alt="Designed by Hannah"></a>
<nav class="main-nav">{links}{lang_menu(lang, page)}</nav>
<div class="small-screen-controls">{lang_menu(lang, page)}
<button type="button" class="menu-toggle" aria-label="{e(n['openMenu'])}" data-open="{e(n['openMenu'])}" data-close="{e(n['closeMenu'])}" aria-expanded="false" aria-controls="small-screen-nav">{svg(MENU, 'icon icon-open')}{svg(CLOSE, 'icon icon-close')}</button></div>
</div>
<div id="small-screen-nav" class="small-screen-nav"><nav>{links}</nav></div>
</header>'''


def footer(lang):
    f = UI[lang]['footer']
    social = lambda href, label, name, icon: (f'<a class="{name}" href="{e(href)}" aria-label="{e(label)}"{"" if href.startswith("mailto") else " target=_blank rel=noreferrer"}>{svg(icon)}</a>')
    return f'''<footer class="site-footer"><div class="site-footer-inner">
<p class="site-name">{e(f['brand'])}</p>
<div class="contact-links">{social('mailto:' + SITE['email'], f['email'], 'email', MAIL)}<div class="social-links">{social(SITE['instagram'], f['instagram'], 'instagram', INSTA)}{social(SITE['facebook'], f['facebook'], 'facebook', FB)}</div></div>
<p class="copyright">© {YEAR} — {e(f['location'])}</p>
</div></footer>'''


def business(lang):
    return {'@type': 'LocalBusiness', '@id': URL + '/#business', 'name': 'Designed by Hannah', 'description': UI[lang]['home']['metaDescription'],
            'url': URL + '/', 'email': SITE['email'], 'image': public('img/share-casa-mallarenga.jpg'), 'areaServed': ['Barcelona'] + sorted({p['location'][lang] for p in PROJECTS}),
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Barcelona', 'addressCountry': 'ES'},
            'founder': {'@type': 'Person', '@id': URL + '/#hannah', 'name': 'Hannah', 'url': URL + '/about'},
            'sameAs': [SITE['instagram'], SITE['facebook']]}


def write(lang, page, title, desc, content, ld, gallery=False, share='casa-mallarenga', kind='website'):
    here = URL + path(lang, page)
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{URL}{path(l, page)}">' for l in LANGS)
    data = json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False).replace('</', '<\\/')
    html = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{here}">
{alts}<link rel="alternate" hreflang="x-default" href="{URL}{path('en', page)}">
<meta property="og:type" content="{kind}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{here}"><meta property="og:locale" content="{ {'en': 'en_GB', 'es': 'es_ES', 'ca': 'ca_ES'}[lang]}">
<meta property="og:image" content="{public(f'img/share-{share}.jpg')}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(ALTS[share][lang])}"><meta property="og:site_name" content="Designed by Hannah"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{BASE}/favicon.ico">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;0,700;1,300;1,400;1,500&amp;family=Jost:ital,wght@0,300;0,400;0,500;0,600;1,400&amp;display=swap">
{f'<link rel="stylesheet" href="{asset("photoswipe.css")}">' if gallery else ''}<link rel="stylesheet" href="{asset('site.css')}">
<script type="application/ld+json">{data}</script>
</head>
<body>
{header(lang, page)}
{content}
{footer(lang)}
<script type="module" src="{asset('site.js')}"></script>
</body>
</html>
'''
    mark = hashlib.sha256((title + desc + content + data).replace(BASE + '/', '/').encode()).hexdigest()[:16]
    if DATES.get(path(lang, page), {}).get('mark') != mark:
        DATES[path(lang, page)] = {'mark': mark, 'date': TODAY}
    rel = path(lang, page).lstrip('/')
    target = OUT / (rel + 'index.html' if rel == '' or rel.endswith('/') else rel + '.html')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, 'utf8')


def project_card(lang, p, eager=False):
    return f'''<a class="project-card" href="{BASE}{path(lang, 'photo/' + p['slug'])}"><div class="project-card-photo">{picture(p['cover'], ALTS[p['cover']][lang], GRID, eager)}</div>
<div class="project-card-caption"><h2>{e(p['title'][lang])}</h2><p class="location">{e(p['location'][lang])}</p></div></a>
'''


def home(lang):
    h = UI[lang]['home']
    cards = ''.join(project_card(lang, p, eager=i == 0) for i, p in enumerate(PROJECTS))
    write(lang, '', h['metaTitle'], h['metaDescription'], f'''<main><section class="portfolio">
<div class="portfolio-heading"><p class="eyebrow">{e(h['eyebrow'])}</p><h1>{e(h['title'])}</h1></div>
<div class="project-grid">
{cards}</div></section></main>''', [business(lang), {'@type': 'WebSite', 'name': 'Designed by Hannah', 'url': URL + '/', 'inLanguage': LANGS}])


def about(lang):
    a = UI[lang]['about']
    cards = ''.join(f'<div><p class="number">0{n}</p><h2>{e(a[f"card{n}Title"])}</h2><p>{e(a[f"card{n}Body"])}</p></div>\n' for n in (1, 2, 3))
    write(lang, 'about', a['metaTitle'], a['metaDescription'], f'''<main class="about">
<section class="introduction"><div class="introduction-columns">
<div class="portrait"><div class="portrait-photo"><div class="portrait-mount" aria-hidden="true"></div><img src="{asset('img/hannah-portrait.webp')}" srcset="{asset('img/hannah-portrait-768.webp')} 768w, {asset('img/hannah-portrait.webp')} 1438w" sizes="(min-width: 1024px) 40vw, 100vw" width="1438" height="1920" alt="{e(a['portraitAlt'])}"></div>
<p class="caption">{e(a['portraitCaption'])}</p></div>
<div class="biography"><h1>{e(a['headingLine1'])}<br><em>{e(a['headingEmphasis'])}</em> {e(a['headingLine2'])}</h1>
<p class="lead">{e(a['intro1'])}</p>
<p>{e(a['intro2'])}</p></div>
</div></section>
<section class="approach"><div class="approach-inner"><div class="approach-points">
{cards}</div></div></section>
<section class="clients"><div class="clients-inner"><p class="eyebrow">{e(a['closingEyebrow'])}</p><p class="statement">{e(a['closingStatement'])}</p><a class="text-link" href="{BASE}{path(lang)}">{e(a['closingCta'])}</a></div></section>
</main>''', [{'@type': 'AboutPage', 'name': a['metaTitle'], 'url': URL + path(lang, 'about'), 'inLanguage': lang, 'about': {'@id': URL + '/#hannah'}},
             {'@type': 'Person', '@id': URL + '/#hannah', 'name': 'Hannah', 'jobTitle': UI[lang]['home']['eyebrow'], 'description': a['intro1'],
              'image': public('img/hannah-portrait.webp'), 'worksFor': {'@id': URL + '/#business'}}])


def contact(lang):
    c = UI[lang]['contact']

    def label(name):
        return f'<label for="{name}">{e(c[name])} <span class="required">{e(c["required"])}</span></label>'

    def inp(name, auto='off', kind='text'):
        return f'<div class="field">{label(name)}<input id="{name}" name="{name}" type="{kind}" autocomplete="{auto}" required></div>'
    text = {k: c[k] for k in ('validation', 'toast', 'submit', 'submitting', 'subscribe')}
    action = SITE['form_endpoint'] or 'mailto:' + SITE['email']
    write(lang, 'contact', c['metaTitle'], c['metaDescription'], f'''<main class="contact"><section><div class="contact-inner">
<h1>{e(c['title'])}</h1>
<p class="introduction-text">{e(c['intro'])}</p>
<div class="form-area"><form id="contact-form" class="contact-form" method="post" action="{e(action)}" data-endpoint="{e(SITE['form_endpoint'])}" data-email="{e(SITE['email'])}" data-text="{e(json.dumps(text, ensure_ascii=False))}">
<fieldset><legend>{e(c['nameLegend'])}</legend><div class="name-fields">{inp('firstName', 'given-name')}{inp('lastName', 'family-name')}</div></fieldset>
{inp('email', 'email', 'email')}
<div class="newsletter"><input type="checkbox" id="subscribe" name="subscribe" value="yes"><label for="subscribe">{e(c['subscribe'])}</label></div>
{inp('subject')}
<div class="field">{label('message')}<textarea rows="7" id="message" name="message" required></textarea></div>
<div class="trap" aria-hidden="true"><input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></div>
<input type="hidden" name="language" value="{lang}">
<button type="submit">{e(c['submit'])}</button>
</form></div></div></section><div id="toast" class="toast" role="status" hidden><strong></strong><p></p></div></main>''',
          [{'@type': 'ContactPage', 'name': c['metaTitle'], 'url': URL + path(lang, 'contact'), 'inLanguage': lang, 'about': {'@id': URL + '/#business'}}, business(lang)])


def rows(body):
    """Desktop layout: paragraphs grouped, portrait photos paired, an odd portrait goes last."""
    out, waiting, i = [], [], 0
    items = list(enumerate(body))

    def flush():
        while len(waiting) >= 2:
            out.append(('photo-pair', [waiting.pop(0), waiting.pop(0)]))
    while i < len(items):
        n, b = items[i]
        if b['type'] == 'p':
            group = []
            while i < len(items) and items[i][1]['type'] == 'p':
                group.append(items[i]); i += 1
            flush(); out.append(('story-text', group)); continue
        if b['orientation'] == 'portrait':
            waiting.append((n, b)); flush()
        else:
            flush(); out.append(('photo-wide', [(n, b)]))
        i += 1
    flush()
    if waiting:
        out.append(('photo-single', [waiting.pop()]))
    return out


def project(lang, p):
    a, title = UI[lang]['article'], p['title'][lang]
    intro = p['intro'][lang]

    def item(n, b):
        if b['type'] == 'p':
            return f'<p class="step-{n + 1}">{e(b["text"][lang])}</p>'
        im, name = IMAGES[b['image']], b['image']
        alt = ALTS[name][lang]
        return (f'<figure class="{b['orientation']} step-{n + 1}"><a href="{asset(largest(name))}" data-photo="{n}" data-w="{im["width"]}" data-h="{im["height"]}" data-srcset="{srcset(name, "webp")}">'
                f'<div class="photo-crop">{picture(name, alt, BODY)}</div></a></figure>')
    story = '\n'.join(f'<div class="{k}">' + '\n'.join(item(n, b) for n, b in group) + '</div>' for k, group in rows(p['body']))
    more = ''.join(f'''<a class="project-card" href="{BASE}{path(lang, 'photo/' + o['slug'])}"><div class="project-card-photo">{picture(o['cover'], ALTS[o['cover']][lang], GRID)}</div><h2>{e(o['title'][lang])}</h2><p class="location">{e(o['location'][lang])}</p></a>
''' for o in [o for o in PROJECTS if o is not p][:3])
    write(lang, 'photo/' + p['slug'], f"{title}: {p['searchTitle'][lang]}", p['searchDescription'][lang], f'''<main class="project"><article>
<header><div class="project-cover">{picture(p['cover'], ALTS[p['cover']][lang], '100vw', True)}</div>
<div class="project-summary"><div class="project-summary-panel"><p class="place-and-date">{e(p['location'][lang])}, {e(p['date'][lang])}</p><h1>{e(title)}</h1><p class="introduction-text">{e(intro)}</p></div></div></header>
<div class="project-body"><div class="story">
{story}
</div>
<div class="project-end"><a class="back-link" href="{BASE}{path(lang)}">{svg(ARROW)}{e(a['back'])}</a></div></div>
</article>
<section class="commission"><div class="commission-inner"><div class="commission-text"><p class="eyebrow">{e(a['ctaEyebrow'])}</p><h2>{e(a['ctaHeading'])}</h2><p>{e(a['ctaBody'])}</p><p>{e(a['ctaClosing'])}</p><a class="button-link" href="{BASE}{path(lang, 'contact')}">{e(a['ctaButton'])}</a></div></div></section>
<section class="more-projects"><div class="more-projects-inner"><p class="eyebrow">{e(a['continue'])}</p><div class="project-row">
{more}</div></div></section></main>''',
          [{'@type': 'VisualArtwork', 'name': title, 'url': URL + path(lang, 'photo/' + p['slug']), 'inLanguage': lang, 'artform': 'Mural', 'artMedium': 'Hand-painted mural',
            'description': intro, 'image': list(dict.fromkeys(public(largest(n)) for n in [p['cover']] + [b['image'] for b in p['body'] if b['type'] == 'img'])),
            'locationCreated': {'@type': 'Place', 'name': p['location'][lang]}, 'creator': {'@type': 'Person', '@id': URL + '/#hannah', 'name': 'Hannah', 'url': URL + '/about'}},
           {'@type': 'BreadcrumbList', 'itemListElement': [
               {'@type': 'ListItem', 'position': 1, 'name': UI[lang]['nav']['work'], 'item': URL + path(lang)},
               {'@type': 'ListItem', 'position': 2, 'name': title, 'item': URL + path(lang, 'photo/' + p['slug'])}]}],
          gallery=True, share=p['cover'], kind='article')


def extras():
    pages = ['', 'about', 'contact'] + ['photo/' + p['slug'] for p in PROJECTS]
    urls = ''
    for page in pages:
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{URL}{path(l, page)}"/>' for h, l in [*zip(LANGS, LANGS), ('x-default', 'en')])
        project = next((p for p in PROJECTS if page == 'photo/' + p['slug']), None)
        photos = []
        if page == 'about':
            photos = ['img/hannah-portrait.webp']
        elif project:
            photos = dict.fromkeys(largest(n) for n in [project['cover']] + [b['image'] for b in project['body'] if b['type'] == 'img'])
        images = ''.join(f'<image:image><image:loc>{public(i)}</image:loc></image:image>' for i in photos)
        urls += ''.join(f'<url><loc>{URL}{path(l, page)}</loc><lastmod>{DATES[path(l, page)]["date"]}</lastmod>{alts}{images}</url>\n' for l in LANGS)
    (OUT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{urls}</urlset>\n', 'utf8')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n')
    projects = '\n'.join(f"- [{p['title']['en']}]({URL}/photo/{p['slug']}): {p['location']['en']}, {p['date']['en']}. {p['intro']['en']}" for p in PROJECTS)
    (OUT / 'llms.txt').write_text(f'''# Designed by Hannah

> Hannah is a Barcelona-based mural artist creating bespoke, hand-painted murals for homes and businesses across the Barcelona region. The site is available in English, Spanish ({URL}/es/) and Catalan ({URL}/ca/).

Contact: {SITE['email']}

## Pages

- [Work]({URL}/): Portfolio of hand-painted mural projects.
- [About]({URL}/about): Hannah's background, approach and design process.
- [Contact]({URL}/contact): Enquire about commissioning a custom mural.

## Projects

{projects}
''', 'utf8')
    (OUT / '404.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Page not found — Designed by Hannah</title><link rel="stylesheet" href="{asset("site.css")}"></head><body><main class="not-found"><div><h1>404</h1><p>Oops! Page not found</p><a href="{BASE}/">Return to Home</a></div></main></body></html>\n', 'utf8')
    (OUT / '.nojekyll').touch()


(OUT / 'assets').mkdir(parents=True, exist_ok=True)
for f in ('site.css', 'site.js', 'photoswipe.css', 'photoswipe.esm.js'):
    shutil.copy(ROOT / 'src' / f, OUT / 'assets' / f)
for l in LANGS:
    home(l); about(l); contact(l)
    for p in PROJECTS:
        project(l, p)
extras()
DATES_FILE.write_text(json.dumps(DATES, indent=1) + '\n')
print(f'Built {len(LANGS) * (3 + len(PROJECTS))} pages into {OUT}')
