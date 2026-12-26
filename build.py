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
GUT = 'w-full px-[clamp(1rem,5vw,4rem)]'
PROSE = 'text-[clamp(1.05rem,1.5vw,1.5rem)] leading-[1.8] text-foreground/85'


def path(lang, page=''):
    """'' is the home page; others look like 'about' or 'photo/teal-jungle'."""
    if lang == 'en':
        return f'/{page}'
    return f'/{lang}/{page}'


def svg(inner, cls):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" class="{cls}" aria-hidden="true">{inner}</svg>')


MAIL = '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>'
INSTA = '<rect width="20" height="20" x="2" y="2" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/>'
FB = '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>'
ARROW = '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>'
CHEVRON = '<path d="m6 9 6 6 6-6"/>'
MENU = '<line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/>'
CLOSE = '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'
CA_FLAG = ('<svg viewBox="0 0 9 6" class="inline-block h-3 w-[18px] rounded-[1px] shadow-sm" aria-hidden="true" preserveAspectRatio="none">'
           '<rect width="9" height="6" fill="#FCDD09"/><g fill="#DA121A">' +
           ''.join(f'<rect y="{y}" width="9" height="0.667"/>' for y in (0.667, 2, 3.333, 4.667)) + '</g></svg>')


def flag(l):
    return CA_FLAG if l == 'ca' else f'<span class="text-base leading-none" aria-hidden="true">{ {"en": "🇬🇧", "es": "🇪🇸"}[l]}</span>'


def srcset(name, fmt):
    return ', '.join(f'{asset(f"img/{name}-{w}.{fmt}")} {w}w' for w in IMAGES[name]['sizes'])


def largest(name):
    return f'img/{name}-{IMAGES[name]["sizes"][-1]}.webp'


def picture(name, alt, sizes, eager=False):
    i = IMAGES[name]
    load_attr = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture class="block h-full w-full"><source type="image/avif" srcset="{srcset(name, "avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{srcset(name, "webp")}" sizes="{sizes}">'
            f'<img src="{asset(largest(name))}" width="{i["width"]}" height="{i["height"]}" alt="{e(alt)}" {load_attr} decoding="async" '
            f'class="h-full w-full object-cover"></picture>')


def lang_menu(lang, page, cls=''):
    items = ''.join(
        f'<a href="{BASE}{path(l, page)}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""} '
        f'class="{"font-medium text-foreground" if l == lang else "text-muted-foreground"}">{flag(l)}<span>{l.upper()}</span></a>' for l in LANGS)
    return (f'<details class="lang {cls}"><summary class="flex items-center gap-1 text-xs uppercase tracking-[0.2em] rounded-sm px-1 py-0.5" '
            f'aria-label="{e(UI[lang]["language"]["label"])}">{flag(lang)}<span class="font-medium">{lang}</span>{svg(CHEVRON, "h-3 w-3 opacity-60")}</summary>'
            f'<div class="lang-menu">{items}</div></details>')


def header(lang, page):
    n = UI[lang]['nav']
    links = ''
    for key, p in (('work', ''), ('about', 'about'), ('contact', 'contact')):
        on = p == page
        cls = 'text-foreground after:absolute after:bottom-0 after:left-0 after:right-0 after:h-[2px] after:bg-secondary' if on else 'text-muted-foreground'
        links += f'<a class="relative transition-colors hover:text-foreground pb-1 {cls}" href="{BASE}{path(lang, p)}"{" aria-current=page" if on else ""}>{e(n[key])}</a>'
    return f'''<header class="site-header fixed top-0 left-0 right-0 z-50 transition-all duration-300 bg-background/40 backdrop-blur-sm">
<div class="container mx-auto flex h-20 md:h-28 items-center justify-between">
<a class="flex items-center group" aria-label="{e(n['home'])}" href="{BASE}{path(lang)}"><img src="{asset('img/logo.webp')}" width="500" height="283" alt="Designed by Hannah" class="h-16 md:h-24 w-auto object-contain"></a>
<nav class="hidden md:flex items-center gap-6 md:gap-10 text-sm uppercase tracking-[0.2em]">{links}{lang_menu(lang, page, 'ml-2 pl-2 border-l border-border')}</nav>
<div class="md:hidden flex items-center gap-2">{lang_menu(lang, page)}
<button type="button" class="menu-toggle inline-flex items-center justify-center h-10 w-10 rounded-md text-foreground hover:bg-secondary transition-colors" aria-label="{e(n['openMenu'])}" data-open="{e(n['openMenu'])}" data-close="{e(n['closeMenu'])}" aria-expanded="false" aria-controls="mobile-nav">{svg(MENU, 'i-open h-6 w-6')}{svg(CLOSE, 'i-close hidden h-6 w-6')}</button></div>
</div>
<div id="mobile-nav" class="md:hidden overflow-hidden transition-[max-height,opacity] duration-300 ease-in-out border-t max-h-0 opacity-0 border-transparent"><nav class="container mx-auto flex flex-col py-4 gap-4 text-sm uppercase tracking-[0.2em]">{links}</nav></div>
</header>'''


def footer(lang):
    f = UI[lang]['footer']
    social = lambda href, label, color, icon: (f'<a href="{e(href)}" aria-label="{e(label)}"{"" if href.startswith("mailto") else " target=_blank rel=noreferrer"} '
                                               f'class="text-foreground/70 {color} transition-colors">{svg(icon, "h-5 w-5")}</a>')
    return f'''<footer class="border-t border-border"><div class="container mx-auto py-10 flex flex-col sm:flex-row items-center justify-between gap-4">
<p class="font-display text-xl text-foreground">{e(f['brand'])}</p>
<div class="flex flex-row items-center gap-4 sm:gap-6">{social('mailto:' + SITE['email'], f['email'], 'hover:text-[#16a34a]', MAIL)}<div class="flex items-center gap-4">{social(SITE['instagram'], f['instagram'], 'hover:text-[#E1306C]', INSTA)}{social(SITE['facebook'], f['facebook'], 'hover:text-[#1877F2]', FB)}</div></div>
<p class="text-xs uppercase tracking-[0.25em] text-muted-foreground">© {YEAR} — {e(f['location'])}</p>
</div></footer>'''


def business(lang):
    return {'@type': 'LocalBusiness', '@id': URL + '/#business', 'name': 'Designed by Hannah', 'description': UI[lang]['home']['metaDescription'],
            'url': URL + '/', 'email': SITE['email'], 'image': public('img/share-casa-mallarenga.jpg'), 'areaServed': ['Barcelona'] + sorted({p['location'][lang] for p in PROJECTS}),
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Barcelona', 'addressCountry': 'ES'},
            'founder': {'@type': 'Person', '@id': URL + '/#hannah', 'name': 'Hannah', 'url': URL + '/about'},
            'sameAs': [SITE['instagram'], SITE['facebook']]}


def write(lang, page, title, desc, content, ld, share='casa-mallarenga', kind='website'):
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
<link rel="stylesheet" href="{asset('site.css')}">
<script type="application/ld+json">{data}</script>
</head>
<body class="min-h-screen bg-background">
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


def home(lang):
    h = UI[lang]['home']
    cards = ''.join(f'''<a class="group block photo-card" href="{BASE}{path(lang, 'photo/' + p['slug'])}"><div class="aspect-[4/5] overflow-hidden bg-muted">{picture(p['cover'], ALTS[p['cover']][lang], GRID, i == 0)}</div>
<div class="pt-4"><h2 class="font-display leading-tight text-foreground group-hover:text-accent-foreground transition-colors text-[clamp(1.35rem,1.75vw,1.85rem)]">{e(p['title'][lang])}</h2><p class="mt-1 text-xs uppercase tracking-[0.2em] text-muted-foreground">{e(p['location'][lang])}</p></div></a>
''' for i, p in enumerate(PROJECTS))
    write(lang, '', h['metaTitle'], h['metaDescription'], f'''<main><section class="{GUT} pt-[clamp(8rem,12vw,10rem)] pb-[clamp(3rem,6vw,5rem)]">
<div class="mb-[clamp(2.5rem,5vw,4rem)] text-center"><p class="text-xs uppercase tracking-[0.3em] text-muted-foreground mb-2">{e(h['eyebrow'])}</p><h1 class="font-display leading-[1.05] text-foreground text-[clamp(2.5rem,7vw,6rem)]">{e(h['title'])}</h1></div>
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-[clamp(1rem,2vw,2rem)] gap-y-[clamp(2.5rem,4vw,4rem)]">
{cards}</div></section></main>''', [business(lang), {'@type': 'WebSite', 'name': 'Designed by Hannah', 'url': URL + '/', 'inLanguage': LANGS}])


def about(lang):
    a = UI[lang]['about']
    cards = ''.join(f'<div><p class="font-display text-5xl font-bold text-primary mb-1">0{n}</p><h2 class="font-display text-2xl font-bold mb-3">{e(a[f"card{n}Title"])}</h2><p class="text-foreground/75 leading-relaxed">{e(a[f"card{n}Body"])}</p></div>\n' for n in (1, 2, 3))
    write(lang, 'about', a['metaTitle'], a['metaDescription'], f'''<main class="pt-28 md:pt-36">
<section class="container mx-auto px-4 pb-16 md:pb-24"><div class="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-16 items-start">
<div class="lg:col-span-5 lg:sticky lg:top-32"><div class="relative"><div class="absolute -inset-3 md:-inset-4 bg-secondary/60 -z-10" aria-hidden="true"></div><img src="{asset('img/hannah-portrait.webp')}" srcset="{asset('img/hannah-portrait-768.webp')} 768w, {asset('img/hannah-portrait.webp')} 1438w" sizes="(min-width: 1024px) 40vw, 100vw" width="1438" height="1920" alt="{e(a['portraitAlt'])}" class="w-full h-auto object-cover shadow-lg"></div>
<p class="hidden lg:block mt-6 text-xs uppercase tracking-[0.3em] text-muted-foreground">{e(a['portraitCaption'])}</p></div>
<div class="lg:col-span-7"><h1 class="font-display text-4xl md:text-6xl lg:text-7xl leading-[1.05] text-foreground mb-8">{e(a['headingLine1'])}<br><span class="italic text-primary">{e(a['headingEmphasis'])}</span> {e(a['headingLine2'])}</h1>
<p class="text-lg md:text-xl leading-relaxed text-foreground/85 mb-6">{e(a['intro1'])}</p>
<p class="text-base md:text-lg leading-relaxed text-foreground/75">{e(a['intro2'])}</p></div>
</div></section>
<section class="bg-secondary/40 border-y border-border"><div class="container mx-auto px-4 py-16 md:py-24"><div class="grid grid-cols-1 md:grid-cols-3 gap-10 md:gap-12">
{cards}</div></div></section>
<section class="container mx-auto px-4 py-16 md:py-24"><div class="max-w-3xl mx-auto text-center"><p class="text-xs uppercase tracking-[0.35em] text-muted-foreground mb-6">{e(a['closingEyebrow'])}</p><p class="font-display text-2xl md:text-3xl leading-snug text-foreground mb-10">{e(a['closingStatement'])}</p><a class="inline-block text-sm uppercase tracking-[0.25em] text-primary border-b border-primary pb-1 hover:text-accent hover:border-accent transition-colors" href="{BASE}{path(lang)}">{e(a['closingCta'])}</a></div></section>
</main>''', [{'@type': 'AboutPage', 'name': a['metaTitle'], 'url': URL + path(lang, 'about'), 'inLanguage': lang, 'about': {'@id': URL + '/#hannah'}},
             {'@type': 'Person', '@id': URL + '/#hannah', 'name': 'Hannah', 'jobTitle': UI[lang]['home']['eyebrow'], 'description': a['intro1'],
              'image': public('img/hannah-portrait.webp'), 'worksFor': {'@id': URL + '/#business'}}])


def contact(lang):
    c = UI[lang]['contact']
    field = 'flex w-full rounded-md border px-3 py-2 ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 bg-secondary/40 border-border/60 focus-visible:ring-primary'

    def inp(name, auto='off', kind='text', small=False):
        cls = 'text-sm text-muted-foreground font-medium' if small else 'text-base font-medium text-foreground'
        return (f'<div class="space-y-2"><label class="{cls}" for="{name}">{e(c[name])} <span class="text-foreground/50 font-normal">{e(c["required"])}</span></label>'
                f'<input class="{field} text-base md:text-sm h-12" id="{name}" name="{name}" type="{kind}" autocomplete="{auto}" required></div>')
    text = {k: c[k] for k in ('validation', 'toast', 'submit', 'submitting', 'subscribe')}
    action = SITE['form_endpoint'] or 'mailto:' + SITE['email']
    write(lang, 'contact', c['metaTitle'], c['metaDescription'], f'''<main class="pt-[clamp(8rem,12vw,10rem)] pb-[clamp(3rem,6vw,5rem)]"><section class="{GUT}"><div class="max-w-4xl mx-auto">
<h1 class="font-display text-5xl md:text-7xl lg:text-8xl leading-[1.02] text-foreground">{e(c['title'])}</h1>
<p class="mt-8 {PROSE} max-w-[60ch]">{e(c['intro'])}</p>
<div class="mt-12"><form id="contact-form" class="space-y-8" method="post" action="{e(action)}" data-endpoint="{e(SITE['form_endpoint'])}" data-email="{e(SITE['email'])}" data-text="{e(json.dumps(text, ensure_ascii=False))}">
<fieldset class="space-y-6"><legend class="text-base font-medium text-foreground mb-2">{e(c['nameLegend'])}</legend><div class="grid grid-cols-1 md:grid-cols-2 gap-6">{inp('firstName', 'given-name', small=True)}{inp('lastName', 'family-name', small=True)}</div></fieldset>
{inp('email', 'email', 'email')}
<div class="flex items-center gap-3"><input type="checkbox" class="check" id="subscribe" name="subscribe" value="yes"><label class="text-sm text-foreground/80 font-normal cursor-pointer" for="subscribe">{e(c['subscribe'])}</label></div>
{inp('subject')}
<div class="space-y-2"><label class="text-base font-medium text-foreground" for="message">{e(c['message'])} <span class="text-foreground/50 font-normal">{e(c['required'])}</span></label><textarea class="{field} min-h-[80px] text-sm resize-y" rows="7" id="message" name="message" required></textarea></div>
<div class="trap" aria-hidden="true"><input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></div>
<input type="hidden" name="language" value="{lang}">
<button class="inline-flex items-center justify-center gap-2 whitespace-nowrap font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:opacity-50 rounded-full px-10 h-12 text-sm uppercase tracking-[0.25em] bg-secondary text-secondary-foreground hover:bg-secondary/80" type="submit">{e(c['submit'])}</button>
</form></div></div></section><div id="toast" class="toast" role="status" hidden><strong></strong><p class="text-sm"></p></div></main>''',
          [{'@type': 'ContactPage', 'name': c['metaTitle'], 'url': URL + path(lang, 'contact'), 'inLanguage': lang, 'about': {'@id': URL + '/#business'}}, business(lang)])


def rows(body):
    """Desktop layout: paragraphs grouped, portrait photos paired, an odd portrait goes last."""
    out, waiting, i = [], [], 0
    items = list(enumerate(body))

    def flush():
        while len(waiting) >= 2:
            out.append(('pair', [waiting.pop(0), waiting.pop(0)]))
    while i < len(items):
        n, b = items[i]
        if b['type'] == 'p':
            group = []
            while i < len(items) and items[i][1]['type'] == 'p':
                group.append(items[i]); i += 1
            flush(); out.append(('text', group)); continue
        if b['orientation'] == 'portrait':
            waiting.append((n, b)); flush()
        else:
            flush(); out.append(('wide', [(n, b)]))
        i += 1
    flush()
    if waiting:
        out.append(('single', [waiting.pop()]))
    return out


def project(lang, p):
    a, title = UI[lang]['article'], p['title'][lang]
    intro = p['intro'][lang]

    def item(n, b):
        if b['type'] == 'p':
            return f'<p class="item {PROSE}" style="--o:{n}">{e(b["text"][lang])}</p>'
        im, name = IMAGES[b['image']], b['image']
        aspect = 'aspect-[4/5]' if b['orientation'] == 'portrait' else 'aspect-[16/9]'
        alt = ALTS[name][lang]
        return (f'<figure class="item{" first" if n == 0 else ""}" style="--o:{n}"><a class="block w-full border border-border cursor-zoom-in" href="{asset(largest(name))}" data-photo="{n}" data-w="{im["width"]}" data-h="{im["height"]}" data-srcset="{srcset(name, "webp")}">'
                f'<div class="{aspect} overflow-hidden bg-muted">{picture(name, alt, BODY)}</div></a></figure>')
    story = '\n'.join(f'<div class="row {k}">' + '\n'.join(item(n, b) for n, b in group) + '</div>' for k, group in rows(p['body']))
    more = ''.join(f'''<a class="group photo-card" href="{BASE}{path(lang, 'photo/' + o['slug'])}"><div class="aspect-[4/5] overflow-hidden bg-muted">{picture(o['cover'], ALTS[o['cover']][lang], GRID)}</div><h2 class="font-display text-2xl mt-4 text-foreground">{e(o['title'][lang])}</h2><p class="mt-1 text-xs uppercase tracking-[0.2em] text-muted-foreground">{e(o['location'][lang])}</p></a>
''' for o in [o for o in PROJECTS if o is not p][:3])
    big = 'text-[clamp(1.05rem,1.4vw,1.35rem)] leading-[1.8] opacity-90'
    write(lang, 'photo/' + p['slug'], f"{title}: {p['searchTitle'][lang]}", p['searchDescription'][lang], f'''<main><article>
<header class="relative"><div class="h-[60vh] sm:h-[70vh] md:h-[80vh] lg:h-[88vh] w-full overflow-hidden bg-muted">{picture(p['cover'], ALTS[p['cover']][lang], '100vw', True)}</div>
<div class="{GUT} -mt-[clamp(4rem,10vw,9rem)] relative"><div class="bg-background border border-border p-[clamp(1.5rem,4vw,3.5rem)] w-full"><p class="text-sm uppercase tracking-[0.2em] text-muted-foreground mb-4">{e(p['location'][lang])}, {e(p['date'][lang])}</p><h1 class="font-display text-5xl md:text-7xl lg:text-8xl leading-[1.02] text-foreground">{e(title)}</h1><p class="mt-8 {PROSE}">{e(intro)}</p></div></div></header>
<div class="{GUT} pt-[clamp(1rem,3vw,2.5rem)] pb-[clamp(3rem,8vw,7rem)]"><div class="story">
{story}
</div>
<div class="max-w-[70ch] lg:max-w-none mx-auto mt-16 pt-8 border-t border-border"><a class="inline-flex items-center gap-2 text-sm uppercase tracking-[0.25em] text-muted-foreground hover:text-foreground transition-colors" href="{BASE}{path(lang)}">{svg(ARROW, 'h-4 w-4')}{e(a['back'])}</a></div></div>
</article>
<section class="border-t border-border bg-accent-light text-accent-light-foreground"><div class="{GUT} py-[clamp(3.5rem,8vw,6.5rem)]"><div class="max-w-[70ch]"><p class="text-sm uppercase tracking-[0.25em] opacity-70">{e(a['ctaEyebrow'])}</p><h2 class="font-display text-4xl md:text-6xl leading-[1.05] mt-4">{e(a['ctaHeading'])}</h2><p class="mt-8 {big}">{e(a['ctaBody'])}</p><p class="mt-4 {big}">{e(a['ctaClosing'])}</p><a class="mt-10 inline-flex items-center gap-2 border border-current px-8 py-4 text-sm uppercase tracking-[0.25em] transition-colors hover:bg-foreground hover:text-background" href="{BASE}{path(lang, 'contact')}">{e(a['ctaButton'])}</a></div></div></section>
<section class="border-t border-border bg-secondary/40"><div class="{GUT} py-[clamp(3rem,6vw,5rem)]"><p class="text-sm uppercase tracking-[0.25em] text-muted-foreground mb-8">{e(a['continue'])}</p><div class="grid grid-cols-1 sm:grid-cols-3 gap-x-[clamp(1rem,2vw,2rem)] gap-y-10">
{more}</div></div></section></main>''',
          [{'@type': 'VisualArtwork', 'name': title, 'url': URL + path(lang, 'photo/' + p['slug']), 'inLanguage': lang, 'artform': 'Mural', 'artMedium': 'Hand-painted mural',
            'description': intro, 'image': list(dict.fromkeys(public(largest(n)) for n in [p['cover']] + [b['image'] for b in p['body'] if b['type'] == 'img'])),
            'locationCreated': {'@type': 'Place', 'name': p['location'][lang]}, 'creator': {'@type': 'Person', '@id': URL + '/#hannah', 'name': 'Hannah', 'url': URL + '/about'}},
           {'@type': 'BreadcrumbList', 'itemListElement': [
               {'@type': 'ListItem', 'position': 1, 'name': UI[lang]['nav']['work'], 'item': URL + path(lang)},
               {'@type': 'ListItem', 'position': 2, 'name': title, 'item': URL + path(lang, 'photo/' + p['slug'])}]}],
          share=p['cover'], kind='article')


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
    (OUT / '404.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Page not found — Designed by Hannah</title><link rel="stylesheet" href="{asset("site.css")}"></head><body><main class="flex min-h-screen items-center justify-center bg-muted"><div class="text-center"><h1 class="mb-4 text-4xl font-bold">404</h1><p class="mb-4 text-xl text-muted-foreground">Oops! Page not found</p><a href="{BASE}/" class="text-primary underline">Return to Home</a></div></main></body></html>\n', 'utf8')
    (OUT / '.nojekyll').touch()


(OUT / 'assets').mkdir(parents=True, exist_ok=True)
(OUT / 'assets/site.css').write_text((ROOT / 'src/base.css').read_text('utf8') + (ROOT / 'src/extra.css').read_text('utf8'), 'utf8')
for f in ('site.js', 'photoswipe.esm.js'):
    shutil.copy(ROOT / 'src' / f, OUT / 'assets' / f)
for l in LANGS:
    home(l); about(l); contact(l)
    for p in PROJECTS:
        project(l, p)
extras()
DATES_FILE.write_text(json.dumps(DATES, indent=1) + '\n')
print(f'Built {len(LANGS) * (3 + len(PROJECTS))} pages into {OUT}')
