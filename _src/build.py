#!/usr/bin/env python3
"""Builds the DataSpark Domains static site (domain.datasparktech.com). Run: python3 _src/build.py"""
import os, json, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://domain.datasparktech.com'
MAIN = 'https://websites.datasparktech.com'
EMAIL = 'domains@datasparktech.com'
UPDATED = 'December 2, 2026'
V = datetime.datetime.now().strftime('%Y%m%d%H%M')

# ---- prices come from the one price list (Admin > Prices): public.catalog (hosting, servers, SSL, mailbox) and
# public.domain_prices. Read live at build time; prices.json is the saved copy used if the database can't be reached.
import urllib.request as _ureq
_PFILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prices.json')
def _load_prices():
    key = 'sb_publishable_lBhvNR5RXAWnSq1cJAeiFQ_TJJDtO-u'
    base = 'https://toptsrkvtjckqjeiplfa.supabase.co/rest/v1/'
    get = lambda q: json.load(_ureq.urlopen(_ureq.Request(base + q, headers={'apikey': key, 'Authorization': 'Bearer ' + key}), timeout=15))
    try:
        data = {'catalog': sorted(get('catalog?select=id,price,every'), key=lambda r: r['id']),
                'domains': get('domain_prices?select=tld,first_year,renewal&active=eq.true&order=sort')}
        if not data['catalog'] or not data['domains']: raise ValueError('empty price list')
        new = json.dumps(data, indent=1) + '\n'
        if not os.path.exists(_PFILE) or open(_PFILE).read() != new: open(_PFILE, 'w').write(new)
        print(f"Prices: {len(data['catalog'])} price list items and {len(data['domains'])} domain endings from the price list")
    except Exception as e:
        data = json.load(open(_PFILE)); print('Prices: using saved prices.json (' + type(e).__name__ + ')')
    return data
_P = _load_prices()
def _num(v):
    v = float(v); return int(v) if v == int(v) else v
CAT = {r['id']: _num(r['price']) for r in _P['catalog']}
HOST = {'free': 0, 'starter': CAT['host_starter'], 'business': CAT['host_business'], 'pro': CAT['host_pro']}
MAILBOX = CAT['mailbox']
# Price tokens in page text, filled in when each page is written: %%P:id%% = price, %%Y:id%% = price x 10 (yearly hosting),
# %%P:a,b,c%% = the lowest of those. Keeps written copy in step with the price list.
import re as _re
def _money(v): return f'${v:,}' if isinstance(v, int) else f'${v:,.2f}'
def fill_prices(html):
    def f(m):
        ids = m.group(2).split(','); v = min(CAT[i] for i in ids)
        return _money(v * 10 if m.group(1) == 'Y' else v)
    out = _re.sub(r'%%([PY]):([a-z0-9_,]+)%%', f, html)
    assert '%%P:' not in out and '%%Y:' not in out, 'unfilled price token'
    return out

def px(i, w=1200, h=None):
    u = f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w={w}'
    return u + (f'&h={h}&fit=crop' if h else '')

def img(i, alt, w=1100, h=None, cls='', eager=False):
    return (f'<img src="{px(i, w, h)}" srcset="{px(i, w // 2, h // 2 if h else None)} {w // 2}w, {px(i, w, h)} {w}w" sizes="(max-width:900px) 100vw, 50vw" '
            f'alt="{alt}" {"" if eager else "loading=\"lazy\" "}decoding="async"{f" class=\"{cls}\"" if cls else ""}>')

I = {  # inline icons (stroke)
 'globe': '<path d="M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z"/><path d="M3.6 9h16.8M3.6 15h16.8M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3Z"/>',
 'shield': '<path d="M12 3 5 6v5c0 4.5 3 8.4 7 10 4-1.6 7-5.5 7-10V6l-7-3Z"/><path d="m9 12 2 2 4-4"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 'layout': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M9 20V9"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 'swap': '<path d="M7 7h12l-3-3M17 17H5l3 3"/>',
 'chat': '<path d="M4 5h16v11H8l-4 4V5Z"/><path d="M8 10h8M8 13h5"/>',
 'pin': '<path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12Z"/><circle cx="12" cy="9" r="2.5"/>',
 'pen': '<path d="M4 20h4L19 9l-4-4L4 16v4Z"/><path d="m13 7 4 4"/>',
 'bell': '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4l2-2Z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
 'route': '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>',
 'phone': '<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18h2"/>',
 'tag': '<path d="M3 12V4h8l10 10-8 8L3 12Z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
}
def ico(n): return f'<span class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[n]}</svg></span>'

LOGO = '<img src="assets/badge.svg" alt="" width="34" height="34">'

NAV = [('domains.html', 'Domains'), ('hosting.html', 'Hosting'), ('email.html', 'Business email'), ('websites.html', 'Websites'), ('templates.html', 'Templates'), ('services.html', 'All services'), ('faq.html', 'Help')]

def search_box(idn='', big=True):
    return f'''<form class="search" role="search"{f' id="{idn}"' if idn else ''}><label class="sr" for="q{idn}">Find a domain</label><input id="q{idn}" type="text" placeholder="yourbusiness.com" autocomplete="off" autocapitalize="off" spellcheck="false" required><button type="submit">Search</button></form>'''

# Domain prices per ending (first year, renewal), from public.domain_prices.
PRICES = {r['tld']: (float(r['first_year']), float(r['renewal'])) for r in _P['domains']}
def pr(t, i=0): return f"${PRICES[t][i]:.2f}"
TLDS = '<div class="tlds">' + ''.join(f'<span class="tld"><b>.{t}</b> {pr(t)}</span>' for t in ['com', 'net', 'org', 'co', 'us', 'xyz', 'io']) + '<span class="tld"><a href="domains.html#prices">All 50 prices</a></span></div>'
PRICE_GROUPS = [
 ('The classics', [('com', 'Almost every business. The one customers type first.'), ('net', 'A strong backup when the .com is taken.'), ('org', 'Nonprofits, clubs, churches and community groups.'), ('us', 'American businesses (US presence required).'), ('info', 'Guides and information sites.'), ('biz', 'Businesses that want "business" in the name.')]),
 ('Startups and tech', [('co', 'Short, brandable startup names.'), ('io', 'Software and tech products.'), ('dev', 'Developers and apps (HTTPS only).'), ('app', 'Mobile and web apps (HTTPS only).'), ('tech', 'Tech companies and gadgets.'), ('cloud', 'Cloud and SaaS services.'), ('xyz', 'Cheap, flexible and memorable.')]),
 ('Your trade', [('restaurant', None), ('cafe', None), ('salon', None), ('fitness', None), ('health', None), ('construction', None), ('photography', None), ('events', None), ('church', None), ('academy', None), ('homes', None), ('consulting', None)]),
 ('Business and brand', [('llc', 'Show you\'re a registered company.'), ('company', None), ('business', None), ('group', None), ('services', None), ('solutions', None), ('agency', None), ('studio', None), ('design', None), ('digital', None), ('marketing', None), ('media', None)]),
 ('Online and personal', [('online', None), ('site', None), ('website', None), ('space', None), ('shop', 'Online stores.'), ('store', 'Online stores.'), ('blog', None), ('me', 'Personal sites and portfolios.'), ('pro', 'Licensed professionals.'), ('page', None), ('club', None), ('live', None), ('life', None), ('world', None)]),
]
def price_rows():
    out = []
    for g, items in PRICE_GROUPS:
        out.append(f'<tr class="grp"><th colspan="4">{g}</th></tr>')
        for t, note in items:
            f, r = PRICES[t]
            out.append(f'<tr data-item="tld:{t}" data-price="{f:.2f}" data-renew="{r:.2f}"><td><b>.{t}</b></td><td>{note or ""}</td><td class="num">${f:.2f}</td><td class="num">${r:.2f}</td></tr>')
    return ''.join(out)

def tidy_title(t, suffix=' | DataSpark Domains', limit=62):
    import html as _h
    vis = _h.unescape(t)
    if len(vis) > limit and t.endswith(suffix):
        t = t[:-len(suffix)]
    return t

def tidy_desc(d, limit=160):
    if len(d) <= limit: return d
    cut = d[:limit]
    i = cut.rfind('. ')
    if i > 90: return cut[:i+1]
    return cut[:cut.rfind(' ')].rstrip(',;:') + '.'

def layout(page, title, desc, body, checkout=False):
    title = tidy_title(SEO_TITLES.get(page, title)); desc = tidy_desc(desc)
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == page else ""}>{t}</a>' for h, t in NAV)
    canon = SITE + '/' + ('' if page == 'index.html' else page)
    ld = json.dumps({"@context": "https://schema.org", "@type": "Organization", "name": "DataSpark Domains", "parentOrganization": {"@type": "Organization", "name": "DataSpark Tech LLC", "url": MAIN}, "url": SITE, "email": EMAIL, "areaServed": "US"})
    dlg = '<dialog id="co" aria-labelledby="coT"><div class="dlg"><button class="x" type="button" aria-label="Close">×</button><div id="coBody"></div></div></dialog>' if checkout else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<link rel="icon" href="favicon.png" type="image/png">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{px(39910848, 1200, 630)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="preconnect" href="https://images.pexels.com">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css?v={V}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<div class="bar">New business? Get a <b>$99 website</b> with your first-year domain free. <a href="websites.html">See the offer</a></div>
<header class="top"><div class="wrap">
  <a class="brand" href="./" aria-label="DataSpark Domains home">{LOGO}<span class="wm"><span class="w">Data<b>Spark</b></span><span class="s">DOMAINS</span></span></a>
  <button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav class="nav" id="nav" aria-label="Main">{nav}<a class="signin" href="https://websites.datasparktech.com/portal/">Sign in</a><a class="cta" href="domains.html#search">Find a domain</a></nav>
</div></header>
<main>
{body}
</main>
<footer><div class="wrap">
  <div class="foot">
    <div><a class="brand dark" href="./">{LOGO}<span class="wm"><span class="w">Data<b>Spark</b></span><span class="s">DOMAINS</span></span></a><p style="margin-top:14px;max-width:34ch">Domains, business email and websites for small businesses. A service of DataSpark Tech LLC, Texas.</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
    <div><h4>Products</h4><ul><li><a href="domains.html">Domain names</a></li><li><a href="domain-name-generator.html">Name generator</a></li><li><a href="hosting.html">Web hosting</a></li><li><a href="https://websites.datasparktech.com/portal/#domains">Manage my account</a></li><li><a href="email.html">Business email</a></li><li><a href="websites.html">Websites</a></li><li><a href="templates.html">Templates</a></li><li><a href="services.html">All services</a></li><li><a href="transfer.html">Transfer a domain</a></li><li><a href="bundle.html">Domain + email + hosting bundle</a></li></ul></div>
    <div><h4>Help</h4><ul><li><a href="help.html">Help center</a></li><li><a href="https://websites.datasparktech.com/status.html">Service status</a></li><li><a href="faq.html">Questions &amp; answers</a></li><li><a href="contact.html">Contact us</a></li><li><a href="{MAIN}/">DataSpark websites</a></li></ul></div>
    <div><h4>Policies</h4><ul><li><a href="terms.html">Domain terms</a></li><li><a href="refund-policy.html">Refund policy</a></li><li><a href="registration-agreement.html">Registration agreement</a></li><li><a href="privacy.html">Privacy policy</a></li><li><a href="abuse.html">Report abuse</a></li><li><a href="http://www.icann.org/en/registrars/registrant-rights-responsibilities-en.htm" rel="noopener">Registrant rights (ICANN)</a></li><li><a href="https://websites.datasparktech.com/terms.html">Website terms</a></li><li><a href="privacy-choices.html">Your Privacy Choices</a></li><li><a href="legal.html">All legal policies</a></li></ul></div>
  </div>
  <div class="foot-bot"><span>© <span id="yr">2026</span> DataSpark Tech LLC. Domains registered by Global Domain Group LLC (Dynadot), an ICANN-accredited registrar. DataSpark is a reseller.</span><span>Prices in USD.</span></div>
</div></footer>
{dlg}
<script src="assets/app.js?v={V}" defer></script>
</body>
</html>
'''

def faq(items):
    return ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items)

def band(h, p, btn, href, cls='sun'):
    return f'<section><div class="wrap"><div class="band"><div><h2>{h}</h2><p>{p}</p></div><a class="btn {cls}" href="{href}">{btn}</a></div></div></section>'

P = {}

# ---------------- HOME ----------------
P['index.html'] = ('DataSpark Domains: domains, business email and websites for small businesses',
 f'Register your business domain from {pr("com")}/yr for .com, with free privacy, add business email from Zoho, Google or Microsoft, and get a $99 website. Real people in Texas set it up for you.',
f'''<section class="hero"><div class="wrap hero-grid">
  <div>
    <h1>Your business name, online today.</h1>
    <p class="lede">Find the perfect domain: .com is {pr('com')} a year, and 50 other endings start at {pr('xyz')}. We include privacy, set up your email and can build the website too, so you can get back to running your business.</p>
    {search_box()}
    {TLDS}
  </div>
  <div class="hero-photo">
    {img(39910848, 'Cafe owner in an apron holding a We are open sign inside his shop', 900, 1125, eager=True)}
    <div class="tag-card a"><span class="dot"></span><span>mainstreetcafe.com<small>Registered · privacy on</small></span></div>
    <div class="tag-card b">.com {pr('com')}/yr, same price to renew</div>
  </div>
</div></section>

<section><div class="wrap">
  <div class="head center"><h2>Everything you need to get online</h2><p>Start with a name. Add what you need, when you need it. Every product is set up by our team, not left to you.</p></div>
  <div class="grid g4">
    <a class="card" href="domains.html" style="text-decoration:none;color:inherit">{ico('globe')}<h3>Domain names</h3><p>.com for {pr('com')}/yr and 50 other endings, with free privacy and DNS.</p></a>
    <a class="card" href="email.html" style="text-decoration:none;color:inherit">{ico('mail')}<h3>Business email</h3><p>you@yourbusiness.com on Zoho, Google Workspace or Microsoft 365.</p></a>
    <a class="card" href="websites.html" style="text-decoration:none;color:inherit">{ico('layout')}<h3>Websites</h3><p>A simple, professional site for $99, built and launched for you.</p></a>
    <a class="card" href="hosting.html" style="text-decoration:none;color:inherit">{ico('shield')}<h3>Web hosting</h3><p>Free static hosting, or your domain and WordPress from %%P:host_starter%%/mo, with free SSL.</p></a>
  </div>
</div></section>

<section class="tint"><div class="wrap">
  <div class="promo">
    <div class="txt">
      <h2>Just started a business?</h2>
      <div class="big">$99</div>
      <p>Get a simple, professional website with your <b>first-year domain free</b> when you stay on our Care plan for the year. See a preview before it goes live. Don't like it? We remake it, or refund the build fee.</p>
      <a class="btn" href="websites.html">See the new business offer</a>
    </div>
    {img(4473093, 'Woman turning the open sign on the blue door of her new cafe', 900, 900)}
  </div>
</div></section>

<section><div class="wrap split">
  <div>
    <h2>Real people. No upsell maze.</h2>
    <p class="lede" style="margin-top:14px">Big registrars make money on add-ons you didn't ask for. We keep it simple: one fair price, the useful extras included, and a small team in Texas who answers your email.</p>
    <ul class="ticks">
      <li>Renewal prices shown before you buy. .com is the same price every year.</li>
      <li>WHOIS privacy, DNS and email forwarding included free.</li>
      <li>Free setup help: we point your domain at your site or email.</li>
      <li>Your domain, in your name. Leave any time with a free transfer code.</li>
    </ul>
    <a class="btn go" href="domains.html#search">Search for your domain</a>
  </div>
  {img(3933017, 'Smiling florist with arms crossed standing at the entrance of her flower shop', 1000, 800)}
</div></section>

<section class="tint"><div class="wrap">
  <div class="head center"><h2>How it works</h2><p>From idea to inbox in an afternoon.</p></div>
  <div class="steps">
    <div class="step"><h3>Search and register</h3><p>Find an available name and check out securely by card, Apple Pay or Google Pay. It's registered in your name within seconds.</p></div>
    <div class="step"><h3>Pick your extras</h3><p>Add business email or a website, or keep just the domain. Reply to your receipt and we handle the setup.</p></div>
    <div class="step"><h3>Go live</h3><p>We connect your domain to your site and email, test everything, and send you a short summary.</p></div>
  </div>
</div></section>

<section><div class="wrap split rev">
  <div>
    <h2>Email that looks like a real business</h2>
    <p class="lede" style="margin-top:14px">Customers trust hello@yourbusiness.com more than a free Gmail address. Pick the provider you like and we set up the mailboxes, DNS records and your phone.</p>
    <div class="grid g3" style="margin:22px 0 26px;gap:12px">
      <div class="card" style="padding:16px"><b>Zoho Mail</b><div class="muted small">$5/user/mo</div></div>
      <div class="card" style="padding:16px"><b>Google</b><div class="muted small">$12/user/mo</div></div>
      <div class="card" style="padding:16px"><b>Microsoft</b><div class="muted small">$12/user/mo</div></div>
    </div>
    <a class="btn line" href="email.html">Compare email plans</a>
  </div>
  {img(8788815, 'Business owner checking email on a laptop and smartphone', 1000, 800)}
</div></section>

<section class="ink"><div class="wrap">
  <div class="head center"><h2>Popular questions</h2></div>
  <div class="narrow" style="margin:0 auto;color:var(--ink)">
  {faq([
   ('Who actually registers my domain?', 'DataSpark Domains is a service of DataSpark Tech LLC. We register domains through Dynadot, an ICANN-accredited registrar, with you listed as the owner.'),
   ('Is privacy really free?', 'Yes. WHOIS privacy is included on every domain where the extension allows it, so your home address and phone stay out of public lookups.'),
   ('Can I get a refund on a domain?', 'Domain registrations are final once registered, because the registry fee is paid immediately. If a registration fails, you are refunded automatically. See our <a href="refund-policy.html">refund policy</a>.'),
   ('Does it auto-renew?', 'No surprise charges. We email you 30 and 7 days before your domain expires with a link to renew at the renewal price you saw when you bought it.'),
  ])}
  <p style="text-align:center;margin-top:24px"><a class="btn sun" href="faq.html">See all questions</a></p>
  </div>
</div></section>

{band('Domain, email and hosting together', f'Save 15% on your first year when you buy all three. A .com bundle starts at ${round((HOST["business"]*10+MAILBOX+PRICES["com"][0])*0.85,2):.2f}.', 'Build my bundle', 'bundle.html', 'go')}
{band('Ready to claim your name?', 'Search takes two seconds. The good names go fast.', 'Find my domain', 'domains.html#search', 'sun')}
''', True)

# ---------------- DOMAINS ----------------
P['domains.html'] = (f'Domain names from {pr("xyz")} with free privacy | DataSpark Domains',
 f'Search and register .com ({pr("com")}/yr), .net, .org, .co, .us and 45 more domain endings. Free WHOIS privacy, DNS, URL and email forwarding, and renewal reminders.',
f'''<section class="page-head" id="search"><div class="wrap">
  <h1>Find your domain</h1>
  <p class="lede">Type a business name or idea. We'll check .com and the other popular endings at once.</p>
  <div style="max-width:820px;margin-top:26px">{search_box('search')}{TLDS}</div>
  <div id="results" aria-live="polite"></div>
</div></section>

<section><div class="wrap">
  <div class="head" id="prices"><h2>Prices for every ending</h2><p>Per year, in US dollars. Some endings have a lower first-year price set by the registry; we show the renewal price right next to it so there are no surprises. Transfers in cost the renewal price and add a year.</p></div>
  <div class="scroll-x"><table class="table prices">
    <thead><tr><th>Extension</th><th>Best for</th><th>First year</th><th>Renews at</th></tr></thead>
    <tbody>{price_rows()}</tbody>
  </table></div>
  <p class="small muted" style="margin-top:12px">Premium names set by the registry are priced individually: <a href="contact.html?topic=premium">request a quote</a>. Domain registrations are non-refundable; see the <a href="refund-policy.html">refund policy</a>.</p>
</div></section>

<section class="tint"><div class="wrap">
  <div class="head center"><h2>Included free with every domain</h2></div>
  <div class="grid g3">
    <div class="card">{ico('lock')}<h3>WHOIS privacy</h3><p>Your personal address, phone and email are replaced with private contact details in public lookups.</p></div>
    <div class="card">{ico('route')}<h3>DNS management</h3><p>Point your domain anywhere: your website, Shopify, Squarespace, Wix or your email provider. We'll do it for you on request.</p></div>
    <div class="card">{ico('arrow')}<h3>URL forwarding</h3><p>Send visitors from your domain to a Facebook page, booking link or existing website.</p></div>
    <div class="card">{ico('mail')}<h3>Email forwarding</h3><p>Use you@yourdomain.com and have messages forwarded to the inbox you already use.</p></div>
    <div class="card">{ico('bell')}<h3>Renewal reminders</h3><p>We email you 30 and 7 days before expiry. No auto-charges you didn't approve.</p></div>
    <div class="card">{ico('swap')}<h3>Free transfer out</h3><p>It's your domain. Ask any time after 60 days and we'll unlock it and send the transfer code.</p></div>
  </div>
</div></section>

<section><div class="wrap split">
  <div>
    <h2>Tips for choosing a great name</h2>
    <ul class="ticks">
      <li><b>Keep it short and easy to say.</b> If you have to spell it on the phone, it's too hard.</li>
      <li><b>Go for .com first.</b> It's what most customers type out of habit.</li>
      <li><b>Add your city or trade</b> when your name is taken: smithplumbingdallas.com works great for local search.</li>
      <li><b>Skip hyphens and numbers.</b> They are easy to forget and easy to mistype.</li>
      <li><b>Buy the matching .net</b> if you want to protect your brand from look-alikes.</li>
    </ul>
    <a class="btn go" href="#search">Start searching</a>
  </div>
  {img(5410081, 'Florist checking an online order on a tablet in her flower shop', 1000, 800)}
</div></section>
{band('Already own a domain somewhere else?', f'Move it to us for the renewal price (.com {pr("com",1)}). That includes a full year added to your registration.', 'Transfer a domain', 'transfer.html', 'sun')}
''', True)

# ---------------- EMAIL ----------------
P['email.html'] = ('Business email on your domain: Zoho, Google Workspace, Microsoft 365 | DataSpark Domains',
 'Professional email at your own domain. Zoho Mail $5, Google Workspace or Microsoft 365 $12 per user per month, with free setup of mailboxes, DNS records and your phone.',
f'''<section class="page-head"><div class="wrap split">
  <div><h1>Business email that builds trust</h1><p class="lede">hello@yourbusiness.com tells customers you're established. Choose your provider and we handle the whole setup, free.</p>
  <a class="btn go" href="#plans">Compare plans</a> <a class="btn line" href="contact.html?topic=email" style="margin-left:8px">Talk to us</a></div>
  {img(6621020, 'Shop owner in an apron answering customer email on a laptop in his store', 1000, 800, eager=True)}
</div></section>

<section id="plans"><div class="wrap">
  <div class="head center"><h2>Pick your provider</h2><p>All three are reliable, secure and work on every phone. Billed monthly, cancel any time.</p></div>
  <div class="grid g3">
    <div class="card feature pick"><span class="ribbon">Best value</span>{ico('mail')}<h3>Zoho Mail</h3><div class="price">$5<small> /user/month</small></div><p>Clean, ad-free business email at the lowest price.</p>
      <ul><li>5 GB storage per user</li><li>Web, iPhone and Android apps</li><li>Spam and virus protection</li><li>Calendar and contacts</li><li>No ads, no data mining</li></ul><a class="btn go" href="contact.html?topic=email-zoho">Get Zoho Mail</a></div>
    <div class="card feature">{ico('mail')}<h3>Google Workspace</h3><div class="price">$12<small> /user/month</small></div><p>Gmail on your domain, plus the Google tools you know.</p>
      <ul><li>30 GB storage per user</li><li>Gmail, Calendar, Drive, Docs</li><li>Google Meet video calls</li><li>Works with the Gmail app</li><li>Shared team drives</li></ul><a class="btn" href="contact.html?topic=email-google">Get Google Workspace</a></div>
    <div class="card feature">{ico('mail')}<h3>Microsoft 365</h3><div class="price">$12<small> /user/month</small></div><p>Outlook on your domain for teams that live in Office.</p>
      <ul><li>50 GB mailbox, 1 TB OneDrive</li><li>Outlook, Teams, web Office apps</li><li>Works with desktop Outlook</li><li>Shared calendars</li><li>Enterprise-grade security</li></ul><a class="btn" href="contact.html?topic=email-microsoft">Get Microsoft 365</a></div>
  </div>
  <p class="small muted" style="text-align:center;margin-top:16px">Prices per mailbox per month. Setup is free. Provider features are set by Zoho, Google and Microsoft and may change.</p>
</div></section>

<section class="tint"><div class="wrap split rev">
  <div>
    <h2>We do the techy part</h2>
    <ul class="ticks">
      <li>Create your mailboxes and aliases (sales@, info@, billing@)</li>
      <li>Add the MX, SPF, DKIM and DMARC records so your mail lands in inboxes, not spam</li>
      <li>Set up email on your phone and computer over a quick call</li>
      <li>Move your old emails over from Gmail, Outlook or your old host</li>
      <li>Add or remove users any time with a quick email</li>
    </ul>
    <a class="btn go" href="contact.html?topic=email">Set up my email</a>
  </div>
  {img(7075408, 'Business inbox open on a laptop with new customer messages', 1000, 800)}
</div></section>

<section><div class="wrap narrow">
  <div class="head"><h2>Email questions</h2></div>
  {faq([
   ('Do I need to buy my domain from you to get email?', 'No. If your domain is registered somewhere else, we can still set up email on it. You just give us access to the DNS settings, or we walk you through it.'),
   ('Can I keep using the Gmail or Outlook app?', 'Yes. Google Workspace works in the Gmail app and Microsoft 365 in Outlook. Zoho has its own app and also works in your phone\'s built-in mail app.'),
   ('How is it billed?', 'Monthly, per mailbox, with no contract. Cancel any time before your next month and you won\'t be charged again. Email subscriptions already paid for are not refunded.'),
   ('What about free email forwarding?', 'Every domain we register includes free email forwarding: you@yourdomain.com can forward to your existing inbox. It\'s a good start, but you can\'t send from your domain the same way, so most businesses upgrade to a real mailbox.'),
  ])}
</div></section>
{band('Need a domain and hosting too?', 'Get all three in one checkout and save 15% on your first year.', 'See the bundle', 'bundle.html', 'go')}
{band('Look professional in every inbox.', 'Tell us how many people need email and we\'ll have you set up within one business day.', 'Get started', 'contact.html?topic=email', 'sun')}
''')

# ---------------- WEBSITES ----------------
P['websites.html'] = ('$99 website with a free first-year domain for new businesses | DataSpark Domains',
 'A simple professional website for $99, built by our team, with your first-year domain free when you stay on the Care plan for 12 months. Free preview before launch.',
f'''<section class="page-head"><div class="wrap split">
  <div><h1>A real website for $99</h1><p class="lede">Built for new and small businesses. We design it, write it with you and launch it on your domain. Your first-year domain is on us when you stay on the Care plan for the year.</p>
  <a class="btn go" href="{MAIN}/flash-sale.html">Claim the $99 offer</a> <a class="btn line" href="templates.html" style="margin-left:8px">Browse templates</a></div>
  {img(3906984, 'Smiling cafe owner standing in her stylish coffee shop', 1000, 800, eager=True)}
</div></section>

<section><div class="wrap">
  <div class="head center"><h2>What you get</h2></div>
  <div class="grid g3">
    <div class="card">{ico('layout')}<h3>Up to 5 pages</h3><p>Home, services, about, gallery and contact, laid out around what your customers need to know.</p></div>
    <div class="card">{ico('phone')}<h3>Mobile-first</h3><p>Looks sharp and loads fast on phones, where most of your visitors will find you.</p></div>
    <div class="card">{ico('pin')}<h3>Set up for Google</h3><p>Page titles, local search basics and Search Console, so nearby customers can find you.</p></div>
    <div class="card">{ico('globe')}<h3>Free first-year domain</h3><p>We register your domain and connect it, free for the first year on the Care plan.</p></div>
    <div class="card">{ico('pen')}<h3>Preview first</h3><p>See the finished site before it goes live. Don't like it? We remake it, or refund the $99 build fee.</p></div>
    <div class="card">{ico('shield')}<h3>Care plan: %%P:care%%/mo</h3><p>Hosting, SSL, backups, security, small edits and support, with a 12-month minimum.</p></div>
  </div>
</div></section>

<section class="tint"><div class="wrap">
  <div class="promo" style="background:var(--go);color:#fff">
    <div class="txt"><h2 style="color:#fff">The new business bundle</h2>
      <p style="color:#e3dbff">$99 website build + free first-year domain + optional business email. One team, one bill, everything connected.</p>
      <ul class="ticks"><li style="color:#efeaff">Website live in about a week</li><li style="color:#efeaff">Domain and SSL included</li><li style="color:#efeaff">Add email from $5/user/mo</li><li style="color:#efeaff">Add an AI chat assistant for $19/mo</li></ul>
      <a class="btn sun" href="{MAIN}/flash-sale.html">Start my website</a></div>
    {img(5920774, 'Food truck owner smiling with arms folded beside his truck', 900, 900)}
  </div>
</div></section>

<section><div class="wrap narrow legal">
  <h2>The fine print, in plain words</h2>
  <ul>
    <li>The $99 covers the website build. If you withdraw before approving your preview, it's refunded.</li>
    <li>After launch, hosting and support continue on the Care plan at %%P:care%%/month with a 12-month minimum, as described in our <a href="{MAIN}/terms.html">website terms</a>.</li>
    <li>The domain is free for the first year as long as you stay on the plan. If the plan is cancelled before 12 months, the domain is billed at $30.</li>
    <li>Domain registrations are non-refundable once registered. Renewals are charged at the renewal price shown for that ending when you bought it (for example, .com renews at {pr('com',1)}/yr).</li>
  </ul>
</div></section>
{band('Let\'s get your business online.', 'Tell us about your business in a 10-minute form. We\'ll do the rest.', 'Get my free preview', MAIN + '/preview.html', 'sun')}
''')


# ---------------- TEMPLATES ----------------
import json as _json
_TD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'websites', '_client-template', 'templates')
_ORDER = ['plumbing','hvac','roofing','cleaning','landscaping','auto-repair','salon','dental','fitness','pet-grooming','restaurant','bakery','real-estate','accountant','photographer']
_T = [(k, _json.load(open(os.path.join(_TD, k + '.json')))) for k in _ORDER if os.path.exists(os.path.join(_TD, k + '.json'))]
def _tc(k, d):
    th = d['site'].get('theme', {}); h = d['site']['heroImage'].replace('w=1600', 'w=800')
    return f"""<article class="tcard" style="--p:{th.get('primary')};--a:{th.get('accent')};--k:{th.get('dark')}">
 <div class="tstage"><div class="tframe"><div class="tbar"><i></i><i></i><i></i></div><div class="tshot"><img class="real" src="{MAIN}/assets/img/templates/{k}.jpg" alt="The {d.get('templateLabel','')} template home page" width="1200" height="656" loading="lazy"></div></div></div>
 <div class="tbody"><small>{d.get('templateIndustry','')}</small><h3>{d.get('templateLabel','')}</h3><p>{d['business']['description']}</p>
 <div class="tctas"><a class="btn line sm" href="{MAIN}/templates/{k}/" target="_blank" rel="noopener">Live preview</a><a class="btn go sm" href="{MAIN}/templates.html#use-{k}">Use this template</a></div></div></article>"""
TPL_STYLE = """<style>
.tgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:28px}
.tcard{background:#fff;border:1px solid var(--line);border-radius:var(--r);overflow:hidden;display:flex;flex-direction:column}
.tstage{height:250px;padding:26px 26px 0;overflow:hidden;perspective:1000px;background:radial-gradient(110% 90% at 15% 0%,var(--a),transparent 60%),linear-gradient(160deg,var(--p),var(--k))}
.tframe{background:#fff;border-radius:10px 10px 0 0;overflow:hidden;transform:rotateX(14deg) rotateY(-12deg);transform-origin:50% 100%;transition:transform .6s cubic-bezier(.2,.8,.2,1);box-shadow:0 28px 50px -18px rgba(0,0,0,.55)}
.tcard:hover .tframe,.tcard:focus-within .tframe{transform:rotateX(3deg) rotateY(-2deg) translateY(-6px)}
.tbar{display:flex;gap:5px;padding:7px 9px;background:#f1f3f6}.tbar i{width:7px;height:7px;border-radius:50%;background:#cfd5dd}
.tshot{position:relative;height:230px;overflow:hidden}.tshot img{width:100%;height:100%;object-fit:cover;object-position:left top}
.tover{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:flex-end;padding:18px;color:#fff;background:linear-gradient(180deg,transparent 30%,rgba(0,0,0,.72))}.tover b{font-size:18px}.tover span{font-size:12px;opacity:.9}
.tbody{padding:22px;display:flex;flex-direction:column;gap:8px;flex:1}.tbody small{color:var(--go);font-weight:700}.tbody h3{margin:0}.tbody p{margin:0;color:var(--ink2);font-size:15px}
.tctas{display:flex;gap:10px;margin-top:auto;padding-top:10px;flex-wrap:wrap}
@media (prefers-reduced-motion:reduce){.tframe{transition:none;transform:none}}
</style>"""
# Premium templates: built by websites/_client-template/premium/gen.py; bought on the websites templates page (Stripe).
_PC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'websites', 'templates', 'premium', 'catalog.json')
_PT = _json.load(open(_PC)) if os.path.exists(_PC) else []
def _pc(t):
    c1, c2, c3 = (t.get('colors') or ['#333', '#888', '#111'])[:3]
    return f"""<article class="tcard pcard" style="--p:{c1};--a:{c2};--k:{c3}">
 <a class="pshot" href="{MAIN}/templates/premium/{t['slug']}/" target="_blank" rel="noopener" aria-label="Open the {t['label']} live preview"><img src="{t.get('hero','')}" alt="" loading="lazy"><span class="pfx">{t.get('fx','')}</span></a>
 <div class="tbody"><div class="ptop"><small>{t['industry']}</small><span class="ptag">Premium</span></div><h3>{t['label']} <span class="pname">{t['name']}</span></h3><p>{t['blurb']}</p>
 <div class="tctas"><a class="btn line sm" href="{MAIN}/templates/premium/{t['slug']}/" target="_blank" rel="noopener">Live preview</a><a class="btn go sm" href="{MAIN}/templates.html#buy-{t['slug']}">Get this template</a></div></div></article>"""
PREM_STYLE = """<style>
.pshot{position:relative;display:block;aspect-ratio:16/10;overflow:hidden;background:linear-gradient(150deg,var(--p),var(--k))}
.pshot img{width:100%;height:100%;object-fit:cover;transition:transform 1.2s cubic-bezier(.2,.8,.2,1)}.pcard:hover .pshot img{transform:scale(1.06)}
.pshot::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,rgba(0,0,0,.55))}
.pfx{position:absolute;z-index:1;left:14px;bottom:12px;font-size:12px;font-weight:700;padding:6px 11px;border-radius:999px;background:var(--a);color:#fff}
.ptop{display:flex;justify-content:space-between;align-items:center;gap:10px}
.ptag{font-size:12px;font-weight:800;padding:4px 10px;border-radius:999px;background:linear-gradient(90deg,#f5c451,#f08a4b);color:#1b1206}
.pname{display:block;font-size:14px;font-weight:600;color:var(--mute);margin-top:2px}
.pprice{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:18px 0 0}.pprice span{padding:9px 14px;border-radius:12px;background:#fff;border:1px solid var(--line);font-size:14px}
.tfilter{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:0 0 28px}.tfilter button{font:600 14px/1 inherit;padding:10px 16px;border-radius:999px;border:1px solid var(--line);background:#fff;cursor:pointer}.tfilter button[aria-pressed=true]{background:var(--ink,#111);color:#fff;border-color:transparent}
.pcard[hidden]{display:none}
</style>"""
_pinds = sorted({t['industry'] for t in _PT})
PREM_SECTION = (f"""<section id="premium"><div class="wrap">
<div class="center" style="margin-bottom:26px;text-align:center"><h2>Premium templates</h2><p class="lede" style="max-width:680px;margin:10px auto 0">{len(_PT)} multi-page designs, each made for one kind of business, with 3D effects, scroll animations and a built-in quote or booking form. Open any live preview and click around.</p>
<div class="pprice"><span><b>%%P:premium_template%%</b> one-time</span><span><b>Free</b> with yearly hosting (%%P:template_year%%/year)</span></div></div>
<div class="tfilter" role="group" aria-label="Filter premium templates by industry"><button type="button" data-f="all" aria-pressed="true">All</button>{''.join(f'<button type="button" data-f="{i}" aria-pressed="false">{i}</button>' for i in _pinds)}</div>
<div class="tgrid">{''.join(_pc(t).replace('class="tcard pcard"', f'class="tcard pcard" data-ind="{t["industry"]}"') for t in _PT)}</div>
<p class="center" style="color:var(--mute);font-size:14px;margin-top:22px">Previews use sample businesses, sample prices and sample reviews, replaced with your real details at setup. Checkout is on our websites store.</p></div></section>
<script>(function(){{var bs=document.querySelectorAll('.tfilter button'),cs=document.querySelectorAll('.pcard');bs.forEach(function(b){{b.addEventListener('click',function(){{bs.forEach(function(x){{x.setAttribute('aria-pressed',x===b?'true':'false')}});var v=b.dataset.f;cs.forEach(function(c){{c.hidden=!(v==='all'||c.dataset.ind===v)}})}})}})}})();</script>""") if _PT else ''
P['templates.html'] = ('Website templates for small businesses: premium and free | DataSpark Domains',
 f'{len(_PT)} premium and {len(_T)} free website templates with 3D effects and scroll animations. Premium is $49, free with yearly hosting; free templates are set up free with $19/month hosting.',
 TPL_STYLE + PREM_STYLE + f"""<section class="page-head"><div class="wrap narrow center">
  <h1>Website templates</h1><p class="lede">{len(_PT)} premium designs made for specific businesses, plus {len(_T)} free ones. Pick one and we set it up on your domain with your name, photos and services.</p>
  <p style="margin-top:18px"><a class="btn go" href="#premium">See premium templates</a> <a class="btn line" href="#free" style="margin-left:8px">See free templates</a></p>
</div></section>
""" + PREM_SECTION + f"""
<section id="free"><div class="wrap"><div class="center" style="margin-bottom:26px;text-align:center"><h2>Free templates</h2><p class="lede" style="max-width:640px;margin:10px auto 0">The template is free. We set it up on your domain, hosting is %%P:template%%/month, and your first-year domain is free.</p></div>
<div class="tgrid">{''.join(_tc(k, d) for k, d in _T)}</div>
<p class="center" style="color:var(--mute);font-size:14px;margin-top:22px">Previews use sample businesses and Pexels photos, replaced with yours at setup. 12-month minimum on the template plan. Domains are non-refundable; if you cancel within 12 months, the free domain is billed at $30.</p></div></section>
""" + band('Want something fully custom instead?', 'Our team builds a site around your brand for $99 with the Care plan.', 'See the $99 offer', 'websites.html', 'sun'))



# ---------------- SERVERS & SSL (resold via ResellersPanel) ----------------
SERVERS = {
 'vps': ('VPS', 'Your own virtual server with full root access. Great for apps, stores and busy sites.', [
   ('vps_4', 'VPS 4', 24, ['4 GB RAM', '80 GB disk', '4 TB bandwidth', 'Full root access', 'Choice of Linux OS'], False),
   ('vps_8', 'VPS 8', 44, ['8 GB RAM', '160 GB disk', '5 TB bandwidth', 'Full root access', 'Choice of Linux OS'], True),
   ('vps_16', 'VPS 16', 84, ['16 GB RAM', '320 GB disk', '6 TB bandwidth', 'Full root access', 'Choice of Linux OS'], False)]),
 'semi': ('Semi-dedicated', 'More power than shared hosting with no server to manage. Unlimited sites on one account.', [
   ('semi_l', 'Semi-dedicated L', 29, ['Unlimited sites', 'Unlimited disk space', 'Unlimited bandwidth', 'Easy control panel', 'One-click app installs'], True),
   ('semi_xl', 'Semi-dedicated XL', 45, ['Unlimited sites', 'Unlimited disk space', 'Unlimited bandwidth', 'Extra CPU and memory', 'Priority resources'], False)]),
 'dedicated': ('Dedicated', 'A whole physical server just for you. Set up by our team within 1 to 3 business days.', [
   ('ded_e3', 'Xeon E3', 119, ['4 cores (Xeon E3-1260L v5)', '16 GB DDR4 RAM', '2 x 240 GB SSD', '10 TB traffic'], False),
   ('ded_d', 'Xeon D', 139, ['8 cores (Xeon D-1541)', '16 GB DDR4 ECC RAM', '2 x 240 GB SSD', '10 TB traffic'], True),
   ('ded_s6', 'Xeon Scalable', 169, ['6 cores (Xeon 3204)', '16 GB DDR4 ECC RAM', '2 x 240 GB NVMe', '10 TB traffic'], False)]),
 'ssl': ('SSL certificates', 'Already a DataSpark website or hosting customer? Your SSL is free and renews itself, so there is nothing to buy. Paid certificates are for sites hosted somewhere else, or when you want a wildcard certificate.', [
   ('ssl_std', 'Standard SSL', 39, ['Secures one domain and www', 'Trusted by all browsers', 'Issued in minutes after verification', 'Works with any host'], False),
   ('ssl_wild', 'Wildcard SSL', 149, ['Secures every subdomain', '*.yourdomain.com', 'Trusted by all browsers', 'Works with any host'], True)]),
}
def server_card(key, name, price, feats, hot, kind):
    if key in CAT:
        if CAT[key] != price: print(f'  PRICE CHECK: {key} card says ${price}, price list says ${CAT[key]}')
        price = CAT[key]
    per = '/year' if kind == 'ssl' else '/month'
    sub = '1-year certificate' if kind == 'ssl' else f'or ${price * 10}/year (2 months free)'
    ribbon = '<span class="ribbon">Popular</span>' if hot else ''
    return (f'<article class="plan srv{" hot" if hot else ""}" data-month="{price}" data-kind="{kind}">{ribbon}<h3>{name}</h3>'
            f'<div class="pr"><span class="amt">${price}</span><span class="per">{per}</span></div><div class="sub srv-sub">{sub}</div>'
            f'<button class="btn {"go" if hot else "line"}" type="button" data-product="{key}" data-item="{key}" data-price="{price}" data-label="{name}" data-kind="{kind}">Choose {name}</button>'
            f'<ul class="ticks">' + ''.join(f'<li>{f}</li>' for f in feats) + '</ul></article>')
SERVER_DETAILS = {
 'vps': ('What a VPS is', 'A virtual private server is your own slice of a powerful machine, with guaranteed CPU, memory and disk that no one else can use. You get full root access and pick the Linux system, so you can install anything you like.',
   ['Custom apps, APIs and databases', 'Online stores that outgrew shared hosting', 'Developers who want full control'],
   ['You want someone else to handle server updates and security (choose Semi-dedicated)']),
 'semi': ('What semi-dedicated hosting is', 'Hosting on a server shared with only a few accounts, so each one gets a big, reserved share of the power. It works like regular hosting, with an easy control panel, email accounts and one-click apps, and the server itself is looked after for you.',
   ['Busy WordPress sites and online stores', 'Agencies hosting many client sites', 'Business email and websites in one place'],
   ['You need root access or custom server software (choose a VPS)']),
 'dedicated': ('What a dedicated server is', 'A whole physical server that is yours alone, with no neighbors sharing the CPU, memory or disks. It suits heavy workloads and anything that needs steady, predictable performance. Our team sets it up with the Linux system you choose.',
   ['High-traffic sites and large stores', 'Heavy databases, game or media servers', 'Companies with strict performance or compliance needs'],
   ["You're just starting out (a VPS is far cheaper and can be upgraded later)"]),
 'ssl': ('When you need a paid certificate', 'Free SSL already shows the padlock and is included with every DataSpark website and hosting plan. A paid certificate is useful when your site is hosted somewhere that does not provide free SSL, or when you want one wildcard certificate to cover all your subdomains.',
   ['Sites hosted with another provider without free SSL', 'Many subdomains (shop., app., portal.) under one certificate', 'Internal tools or servers you manage yourself'],
   ['Your site is hosted with DataSpark (SSL is already free)']),
}
def server_detail(k):
    t, d, good, notfor = SERVER_DETAILS[k]
    return (f'<div class="sdet"><div><h3>{t}</h3><p>{d}</p></div><div><h4>Great for</h4><ul class="ticks">' + ''.join(f'<li>{x}</li>' for x in good) + '</ul>'
            f'<h4>Not the best fit if</h4><ul class="nots">' + ''.join(f'<li>{x}</li>' for x in notfor) + '</ul></div></div>')
SERVER_GUIDE = [
 ('Website hosting', 'From $0', 'Small business sites, landing pages, WordPress', 'Nothing. We run everything.', '#plans'),
 ('Semi-dedicated', 'From $29/mo', 'Busy sites, many sites, email in one place', 'Nothing. We look after the server.', 'semi'),
 ('VPS', f'From ${min(CAT["vps_4"], CAT["vps_8"], CAT["vps_16"])}/mo', 'Custom apps, stores, developers', 'Your software and updates. We help with setup.', 'vps'),
 ('Dedicated', f'From ${min(CAT["ded_e3"], CAT["ded_d"], CAT["ded_s6"])}/mo', 'Heavy traffic and big databases', 'Your software and updates. We help with setup.', 'dedicated'),
]
HL = ' class="hl"'
SERVER_CMP = [
 ('Starting price', [f'$0 (paid from ${HOST["starter"]}/mo)', f'${min(CAT["semi_l"], CAT["semi_xl"])}/mo', f'${min(CAT["vps_4"], CAT["vps_8"], CAT["vps_16"])}/mo', f'${min(CAT["ded_e3"], CAT["ded_d"], CAT["ded_s6"])}/mo']),
 ('Server power', ['Shared, plenty for most small sites', 'A large reserved share', 'Guaranteed CPU and memory', 'A whole physical server']),
 ('Root access', ['No', 'No', 'Yes', 'Yes']),
 ('Control panel', ['Your DataSpark portal or WordPress', 'Yes, with one-click apps', 'No, you work over SSH', 'Optional control panel, or none']),
 ('Email accounts', ['Add-on from $5/user', 'Included', 'Set up yourself', 'Set up yourself or in the panel']),
 ('Who maintains the server', ['We do', 'We do', 'You do', 'You do']),
 ('Free SSL', ['Included', 'Included', 'Free Let&rsquo;s Encrypt, you install it', 'Free Let&rsquo;s Encrypt, you install it']),
 ('Setup time', ['Minutes', 'Usually within a day', 'Usually within a day', '1 to 3 business days']),
 ('14-day money-back', ['Yes', 'Yes', 'Yes', 'Until the server is set up']),
]
SERVER_FAQ = [
 ('Which one should I pick?', 'If you have a normal business website, our regular hosting plans above are all you need. Pick semi-dedicated when a site gets busy or you run many sites and want email included, with no server to look after. Pick a VPS when you need root access or custom software. Pick dedicated for heavy, steady workloads. Not sure? Email us what you run and we will recommend one.'),
 ('What does unmanaged mean?', 'On a VPS or dedicated server you get full control, and you are responsible for installing software, updates and security. We set the server up with the Linux system you choose and answer setup questions. Semi-dedicated is different: the server is maintained for you.'),
 ('Which operating systems can I choose?', 'Popular Linux systems such as Ubuntu, Debian and AlmaLinux. Tell us your preference when you order (Ubuntu is used if you have none). Windows is not offered.'),
 ('How fast is setup?', 'Semi-dedicated and VPS accounts are usually ready within one business day, often within minutes. Dedicated servers take 1 to 3 business days because the hardware is prepared for you. Your login details arrive by email.'),
 ('Can I upgrade later?', 'Yes. Move from a hosting plan to semi-dedicated, from a smaller VPS to a bigger one, or from a VPS to dedicated. Open a request in your portal and our team will plan the move with you.'),
 ('Are backups included?', 'Semi-dedicated accounts include backups through the control panel. On a VPS or dedicated server, backups are yours to set up, and we can point you to simple options.'),
 ('Do I get free SSL on a server?', 'Semi-dedicated includes free SSL. On a VPS or dedicated server you can install a free Let&rsquo;s Encrypt certificate yourself, or buy a paid certificate here.'),
 ('How do billing and cancelling work?', 'Pay monthly, or yearly and get 2 months free. Cancel any time in your portal and keep the service until the end of the period you paid for. New VPS and semi-dedicated plans can be refunded within 14 days; dedicated servers are not refundable once set up, and SSL certificates are not refundable once issued.'),
 ('A server shows "Sold out". What now?', 'Dedicated servers are real machines and stock changes daily. Pick another model, or email us and we will tell you when it is back.'),
]
SERVERS_HTML = f'''<section id="servers" class="tint"><div class="wrap">
  <div class="head center"><h2>Need more power?</h2><p>When a regular hosting plan isn&rsquo;t enough: semi-dedicated hosting, VPS and dedicated servers, plus paid SSL certificates. Pay monthly or yearly, and our team handles the setup.</p></div>
  <div class="sguide">{''.join(f'<a class="card" href="{"#plans" if h == "#plans" else "#servers"}"{"" if h == "#plans" else f' data-goto="{h}"'}><h3>{n}</h3><b class="from">{pr_}</b><p><span>Best for</span>{bf}</p><p><span>You manage</span>{ym}</p></a>' for n, pr_, bf, ym, h in SERVER_GUIDE)}</div>
  <div class="switches" style="margin:34px auto 26px"><div class="seg" role="tablist" aria-label="Server type">{''.join(f'<button type="button" role="tab" data-stab="{k}" aria-pressed="{"true" if i == 0 else "false"}">{v[0]}</button>' for i, (k, v) in enumerate(SERVERS.items()))}</div></div>
  {''.join(f'<div class="stab" data-spanel="{k}"{" hidden" if i else ""}><p class="center" style="color:var(--mute);margin:-8px auto 22px;max-width:640px">{v[1]}</p><div class="plans n{len(v[2])}">' + ''.join(server_card(*p, k) for p in v[2]) + '</div>' + server_detail(k) + '</div>' for i, (k, v) in enumerate(SERVERS.items()))}
  <p class="center small" style="color:var(--mute);margin-top:18px">Servers are unmanaged unless noted: you get full control, and our team helps with setup questions. Prices in USD; cancel any time from your portal. New paid plans have a 14-day money-back guarantee, except dedicated servers and SSL certificates once they are issued.</p>
</div></section>
<section><div class="wrap">
  <div class="head center"><h2>Hosting, semi-dedicated, VPS or dedicated?</h2><p>How the options compare, side by side.</p></div>
  <div class="cwrap"><table class="ctable scmp"><thead><tr><th scope="col"></th><th scope="col">Website hosting</th><th scope="col" class="hl">Semi-dedicated</th><th scope="col">VPS</th><th scope="col">Dedicated</th></tr></thead>
  <tbody>{''.join(f'<tr><th scope="row">{r}</th>' + ''.join(f'<td{HL if i == 1 else ""}>{c}</td>' for i, c in enumerate(cells)) + '</tr>' for r, cells in SERVER_CMP)}</tbody></table></div>
</div></section>
<section class="tint"><div class="wrap narrow">
  <div class="head center"><h2>Server and SSL questions</h2></div>
  {faq(SERVER_FAQ)}
</div></section>
'''

# ---------------- HOSTING ----------------
CHK = '<svg viewBox="0 0 20 20" aria-label="Included" role="img"><path d="M5 10.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
NO = '<span class="no" aria-label="Not included">&ndash;</span>'
HPLANS = [
 ('free', 'Free', 'Try it, or host a simple page.', False,
  {'static': ['1 static website', 'Free yourname.pages.dev address', 'Free SSL and global network', 'Unmetered bandwidth', 'Uploads up to 25 MB, 300 files', 'Email support'],
   'wordpress': ['Static sites only', 'Switch to Static to start free', 'Upgrade any time']}),
 ('starter', 'Starter', 'Your own domain, done right.', False,
  {'static': ['1 website', '1 custom domain with free SSL', 'Unmetered bandwidth', 'Uploads up to 100 MB, 1,500 files', 'Free site move', 'Support within 1 business day'],
   'wordpress': ['1 WordPress site', 'WordPress installed for you', 'Free SSL on your domain', 'Free site move', 'Support within 1 business day']}),
 ('business', 'Business', 'For growing businesses.', True,
  {'static': ['Up to 3 custom domains', 'Uploads up to 250 MB, 5,000 files', 'Unmetered bandwidth', 'Free site move', 'Priority support (same day)', 'Help connecting forms and analytics'],
   'wordpress': ['Up to 3 WordPress sites', 'WordPress installed for you', 'Free SSL on every domain', 'Free site moves', 'Priority support (same day)']}),
 ('pro', 'Pro', 'Agencies and busy sites.', False,
  {'static': ['Up to 10 custom domains', 'Uploads up to 500 MB, 15,000 files', 'Unmetered bandwidth', 'Free site moves', 'Priority support (same day)', '30 min of hands-on help a month'],
   'wordpress': ['Up to 10 WordPress sites', 'WordPress installed for you', 'Free SSL on every domain', 'Free site moves', 'Priority support (same day)', '30 min of hands-on help a month']}),
]
def hplan(tier, name, tag, hot, feats):
    price = HOST[tier]
    lists = ''.join(f'<ul class="ticks" data-show="{t}"{" hidden" if t != "static" else ""}>' + ''.join(f'<li>{f}</li>' for f in fl) + '</ul>' for t, fl in feats.items())
    ribbon = '<span class="ribbon">Most popular</span>' if hot else ''
    label = 'Start free' if tier == 'free' else 'Choose ' + name
    item = f' data-item="host_{tier}" data-price="{price}"' if tier != 'free' else ''
    return (f'<article class="plan{" hot" if hot else ""}" data-tier="{tier}" data-month="{price}"{item}>{ribbon}<h3>{name}</h3><p class="tagline">{tag}</p>'
            f'<div class="pr"><span class="amt">${price}</span><span class="per">/month</span></div><div class="sub">&nbsp;</div>'
            f'<button class="btn {"go" if hot else "line"}" type="button" data-pick="{tier}">{label}</button>{lists}</article>')
ROWS = [
 ('Websites', ['1', '1', 'Up to 3', 'Up to 10']),
 ('Custom domains', [NO, '1', '3', '10']),
 ('Free SSL (HTTPS)', [CHK, CHK, CHK, CHK]),
 ('Global network (300+ cities)', [CHK, CHK, CHK, CHK]),
 ('Bandwidth', ['Unmetered', 'Unmetered', 'Unmetered', 'Unmetered']),
 ('Upload size per deploy (static)', ['25 MB', '100 MB', '250 MB', '500 MB']),
 ('Files per site (static)', ['300', '1,500', '5,000', '15,000']),
 ('WordPress', [NO, '1 site', 'Up to 3 sites', 'Up to 10 sites']),
 ('Upload a ZIP from your portal', [CHK, CHK, CHK, CHK]),
 ('Free site move from another host', [NO, CHK, CHK, CHK]),
 ('Support', ['Email', '1 business day', 'Same day', 'Same day']),
 ('Hands-on help', [NO, NO, NO, '30 min / month']),
 ('Money-back guarantee', [NO, '14 days', '14 days', '14 days']),
]
HOST_CSS = '''<style>
.hhero{background:linear-gradient(160deg,#120a33 0%,#2a1470 55%,#5B2EC9 100%);color:#fff;padding:80px 0 120px;position:relative;overflow:hidden}
.hhero h1{color:#fff;max-width:760px}.hhero .lede{color:#e3dbff;max-width:640px}
.hhero .orb{position:absolute;border-radius:50%;filter:blur(60px);opacity:.45}.hhero .o1{width:420px;height:420px;background:#ffd23f;right:-120px;top:-120px}.hhero .o2{width:360px;height:360px;background:#7A4DF0;left:-120px;bottom:-160px}
.hstats{display:flex;flex-wrap:wrap;gap:28px;margin-top:30px}.hstats div{display:flex;flex-direction:column}.hstats b{font:800 30px var(--display);color:#fff}.hstats span{color:#cfc3ff;font-size:14px}
.switches{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin:-60px auto 34px;position:relative;z-index:2}
.seg{display:inline-flex;background:#fff;border-radius:999px;padding:5px;box-shadow:0 10px 30px rgba(15,31,51,.18)}
.seg button{border:0;background:transparent;font:600 15px var(--body);padding:10px 18px;border-radius:999px;cursor:pointer;color:var(--ink2)}
.seg button[aria-pressed=true]{background:var(--go);color:#fff}.seg em{font-style:normal;font-size:12px;background:var(--sun);color:var(--ink);padding:2px 7px;border-radius:999px;margin-left:6px}
.plans{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.plan{position:relative;background:#fff;border:1px solid var(--line);border-radius:20px;padding:28px 24px;display:flex;flex-direction:column;transition:transform .25s,box-shadow .25s}
.plan:hover{transform:translateY(-4px);box-shadow:0 20px 40px -18px rgba(15,31,51,.35)}
.plan.hot{border:2px solid var(--go);box-shadow:0 24px 50px -22px rgba(91,46,201,.6)}
.plan.off{opacity:.55}
.plans.n2{grid-template-columns:repeat(2,minmax(0,360px));justify-content:center}.plans.n3{grid-template-columns:repeat(3,1fr)}
.ribbon{position:absolute;top:-13px;left:24px;background:var(--go);color:#fff;font:700 12px var(--body);padding:5px 12px;border-radius:999px}
.plan h3{margin:0;font-size:22px}.plan .tagline{color:var(--mute);margin:4px 0 16px;font-size:15px}
.plan .pr{display:flex;align-items:baseline;gap:4px}.plan .amt{font:800 44px var(--display);line-height:1}.plan .per{color:var(--mute);font-weight:600}
.plan .sub{color:var(--go);font-size:13px;font-weight:600;min-height:20px;margin:6px 0 16px}
.plan .btn{width:100%;margin-bottom:6px}.plan .ticks{margin:16px 0 0}.plan .ticks li{font-size:15px}
.ctable{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;font-size:15px}
.ctable th,.ctable td{padding:14px 16px;text-align:center;border-bottom:1px solid var(--line)}.ctable tr:last-child td,.ctable tr:last-child th{border-bottom:0}
.ctable th:first-child,.ctable td:first-child{text-align:left;color:var(--ink2)}.ctable thead th{background:#f7f5ff;font-weight:700}
.ctable td svg{width:20px;height:20px;color:var(--go)}.ctable .no{color:#b8b3c9}.ctable .hl{background:#faf8ff}
.cwrap{overflow-x:auto}
.why{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.how{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;counter-reset:s}
.how .card{position:relative;padding-top:60px}.how .card:before{counter-increment:s;content:counter(s);position:absolute;top:22px;left:26px;width:28px;height:28px;border-radius:50%;background:var(--go);color:#fff;font-weight:700;display:grid;place-items:center;font-size:14px}
@media (max-width:980px){.plans,.plans.n3{grid-template-columns:1fr 1fr}.why,.how{grid-template-columns:1fr}}
@media (max-width:600px){.plans,.plans.n2,.plans.n3{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){.plan{transition:none}}
</style>'''
_rows = ''.join(f'<tr><th scope="row" style="font-weight:500">{r}</th>' + ''.join(f'<td{" class=hl" if i == 2 else ""}>{v}</td>' for i, v in enumerate(vals)) + '</tr>' for r, vals in ROWS)
P['hosting.html'] = ('Web hosting from $0: static and WordPress hosting with free SSL | DataSpark Domains',
 'Fast web hosting for small businesses. Free static hosting, or %%P:host_starter%%, %%P:host_business%% and %%P:host_pro%% plans with your own domain, free SSL, WordPress, free site moves and real support. Yearly plans get 2 months free.',
 HOST_CSS + f'''
<section class="hhero"><i class="orb o1"></i><i class="orb o2"></i><div class="wrap" style="position:relative">
  <h1>Web hosting that's fast, simple and actually supported.</h1>
  <p class="lede">Host a static site free, or get your own domain, WordPress and free site moves from %%P:host_starter%% a month. Every plan runs on a global network with free SSL, and real people in Texas answer your emails.</p>
  <div class="hstats"><div><b>$0</b><span>to start, no card</span></div><div><b>300+</b><span>network locations</span></div><div><b>Free</b><span>SSL on every plan</span></div><div><b>14 days</b><span>money-back on paid plans</span></div></div>
</div></section>
<section id="plans" style="padding-top:0"><div class="wrap">
  <div class="switches">
    <div class="seg" role="group" aria-label="Site type"><button type="button" data-type="static" aria-pressed="true">Static sites</button><button type="button" data-type="wordpress" aria-pressed="false">WordPress</button></div>
    <div class="seg" role="group" aria-label="Billing"><button type="button" data-interval="month" aria-pressed="true">Monthly</button><button type="button" data-interval="year" aria-pressed="false">Yearly<em>2 months free</em></button></div>
  </div>
  <div class="plans">{''.join(hplan(*p) for p in HPLANS)}</div>
  <p class="center small" style="color:var(--mute);margin-top:18px">Prices in USD. Paid plans renew automatically until you cancel, which you can do any time from your portal. New paid plans have a 14-day money-back guarantee.</p>
</div></section>

<section class="tint"><div class="wrap">
  <div class="head center"><h2>Compare plans</h2><p>The same fast network on every plan. Higher plans add domains, room to grow and hands-on help.</p></div>
  <div class="cwrap"><table class="ctable"><thead><tr><th scope="col">Feature</th><th scope="col">Free</th><th scope="col">Starter</th><th scope="col" class="hl">Business</th><th scope="col">Pro</th></tr></thead>
  <tbody>{_rows}<tr><th scope="row" style="font-weight:500">Price</th><td>$0</td><td>%%P:host_starter%%/mo or %%Y:host_starter%%/yr</td><td class="hl">%%P:host_business%%/mo or %%Y:host_business%%/yr</td><td>%%P:host_pro%%/mo or %%Y:host_pro%%/yr</td></tr></tbody></table></div>
</div></section>

''' + SERVERS_HTML + f'''
<section><div class="wrap">
  <div class="head center"><h2>Why host with DataSpark</h2></div>
  <div class="why">
    <div class="card">{ico('globe')}<h3>Fast everywhere</h3><p>Static sites are served from Cloudflare's global network, close to every visitor, with no servers for you to patch.</p></div>
    <div class="card">{ico('lock')}<h3>Secure by default</h3><p>Free SSL on every site and domain, renewed automatically, so the padlock is always there.</p></div>
    <div class="card">{ico('chat')}<h3>Real human support</h3><p>Email a real person who can actually fix things. Business and Pro get same-day answers.</p></div>
    <div class="card">{ico('swap')}<h3>Free site moves</h3><p>Coming from GoDaddy, Bluehost or anywhere else? On paid plans we move your site for you.</p></div>
    <div class="card">{ico('layout')}<h3>Upload and go</h3><p>Drop a ZIP of your site in the portal and it's live in seconds. Update it the same way any time.</p></div>
    <div class="card">{ico('tag')}<h3>Honest pricing</h3><p>The renewal price is shown next to every domain before you buy. No hidden fees, cancel any time.</p></div>
  </div>
</div></section>

<section class="tint"><div class="wrap">
  <div class="head center"><h2>Live in three steps</h2></div>
  <div class="how">
    <div class="card"><h3>Pick a plan</h3><p>Start free, or choose a paid plan with your own domain. Pay securely by card, Apple Pay or Google Pay.</p></div>
    <div class="card"><h3>Upload your site</h3><p>Sign in to your portal with your email and upload a ZIP. WordPress plans are set up by our team, usually within one business day.</p></div>
    <div class="card"><h3>Connect your domain</h3><p>Add your domain in the portal and we show you exactly which records to set. Domains bought here are connected for you.</p></div>
  </div>
</div></section>

<section><div class="wrap narrow">
  <div class="head center"><h2>Hosting questions</h2></div>
  {faq([
   ('What is a static site?', "A site made of files (HTML, CSS, JavaScript, images) with no server code. Most small business sites, landing pages, portfolios and site-builder exports are static, and they're the fastest and most secure kind of site."),
   ('Can I run PHP, a database or WordPress on a static plan?', 'Not on static plans. Choose WordPress at the top of the page for WordPress hosting, or contact us for anything custom.'),
   ('How do I upload my site?', 'After signing up, sign in to your portal at websites.datasparktech.com/portal with the same email, open Hosting and upload a ZIP that has index.html at the top. It goes live in seconds.'),
   ('Do you include email?', "Hosting plans don't include mailboxes. Add business email from $5/user/month on Zoho, Google Workspace or Microsoft 365."),
   ('Can I switch plans later?', 'Yes. Upgrade or downgrade from your portal any time. Changes are prorated, so you only pay the difference.'),
   ('What if I want a refund?', 'New paid plans can be refunded in full within 14 days of the first payment. Just email us. After that you can cancel any time and keep your plan until the end of the period you paid for.'),
  ])}
</div></section>
{band('Starting from scratch?', 'Domain + business email + hosting in one checkout, 15% off year one.', 'See the bundle', 'bundle.html', 'go')}
{band('Need a domain first?', f'.com is {pr("com")}/yr with free privacy, and connect to your hosting for free.', 'Find a domain', 'domains.html', 'sun')}
<dialog id="hd" aria-label="Choose a hosting plan"><div class="dlg"><button class="x" type="button" aria-label="Close">×</button><div id="hdBody"></div></div></dialog>
''')

# ---------------- SERVICES ----------------
P['services.html'] = ('All services: domains, email, websites, SSL, forwarding and more | DataSpark Domains',
 'Everything DataSpark Domains offers: domain registration and transfers, free privacy, DNS and forwarding, business email, websites, SSL, AI chat assistant, logos and Google Business Profile setup.',
f'''<section class="page-head"><div class="wrap"><h1>All services</h1><p class="lede">Start with a domain, add what helps. Prices are per year unless shown otherwise, and setup is always done by our team.</p></div></section>

<section style="padding-top:20px"><div class="wrap">
  <h2 style="font-size:28px;margin-bottom:18px">Domains</h2>
  <div class="grid g3">
    <div class="card feature">{ico('globe')}<h3>Domain registration</h3><div class="price">{pr('com')}<small> /yr .com</small></div><p>Plus .net, .org, .co, .us and 45 more endings from {pr('xyz')}. Renewal prices shown up front.</p><a class="btn go sm" href="domains.html#search" style="margin-top:16px">Search</a></div>
    <div class="card feature">{ico('swap')}<h3>Domain transfer</h3><div class="price">{pr('com',1)}<small> .com, incl. 1 year</small></div><p>Move a domain from GoDaddy, Namecheap or anywhere else. We guide you through it.</p><a class="btn sm" href="transfer.html" style="margin-top:16px">Transfer</a></div>
    <div class="card feature">{ico('tag')}<h3>Premium names</h3><div class="price">Quote</div><p>Want a name that's taken or registry-premium? We'll check the price and options.</p><a class="btn sm" href="contact.html?topic=premium" style="margin-top:16px">Ask us</a></div>
  </div>

  <h2 style="font-size:28px;margin:48px 0 18px">Grow your business</h2>
  <div class="grid g3">
    <div class="card feature"><h3>Online store</h3><div class="price">%%P:store_build%% or %%P:store_monthly%%/mo</div><p>Your own store with secure Stripe checkout.</p><a class="btn sm" href="https://websites.datasparktech.com/online-store.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Online booking</h3><div class="price">%%P:booking%%/mo</div><p>Customers book appointments on your website.</p><a class="btn sm" href="https://websites.datasparktech.com/online-booking.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Local SEO</h3><div class="price">%%P:seo%%/mo</div><p>Show up when nearby customers search.</p><a class="btn sm" href="https://websites.datasparktech.com/local-seo.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Google profile management</h3><div class="price">%%P:gbp_mgmt%%/mo</div><p>Weekly posts, photos and review replies.</p><a class="btn sm" href="https://websites.datasparktech.com/google-business-profile-management.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Branding kit</h3><div class="price">%%P:branding%%</div><p>Logo, colors, fonts and print-ready files.</p><a class="btn sm" href="https://websites.datasparktech.com/branding.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Website care</h3><div class="price">%%P:care_any%%/mo</div><p>Updates, backups and edits for any site.</p><a class="btn sm" href="https://websites.datasparktech.com/website-care.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Site &amp; email move</h3><div class="price">$99, free with hosting</div><p>We move your site and mailboxes for you.</p><a class="btn sm" href="https://websites.datasparktech.com/website-migration.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Reseller program</h3><div class="price">20% off</div><p>For agencies and freelancers.</p><a class="btn sm" href="https://websites.datasparktech.com/reseller.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature"><h3>Custom software &amp; AI</h3><div class="price">Quote</div><p>Apps, portals, chatbots and automation built for your business.</p><a class="btn sm" href="https://datasparktech.com/services.html" style="margin-top:16px">Learn more</a></div>
  </div>

  <h2 style="font-size:28px;margin:48px 0 18px">Included free</h2>
  <div class="grid g4">
    <div class="card">{ico('lock')}<h3>WHOIS privacy</h3><p>Keeps your personal details private.</p></div>
    <div class="card">{ico('route')}<h3>DNS hosting</h3><p>Fast, reliable DNS, managed for you.</p></div>
    <div class="card">{ico('arrow')}<h3>URL forwarding</h3><p>Point your domain at any page.</p></div>
    <div class="card">{ico('mail')}<h3>Email forwarding</h3><p>Forward you@domain to your inbox.</p></div>
    <div class="card">{ico('shield')}<h3>SSL certificate</h3><p>Free and automatic for every DataSpark website and hosting plan. Paid certificates from %%P:ssl_std%%/yr for sites hosted elsewhere.</p></div>
    <div class="card">{ico('bell')}<h3>Renewal reminders</h3><p>Never lose your name by accident.</p></div>
    <div class="card">{ico('swap')}<h3>Transfer out</h3><p>Free unlock and transfer code.</p></div>
    <div class="card">{ico('chat')}<h3>Human support</h3><p>Email a real person in Texas.</p></div>
  </div>

  <h2 style="font-size:28px;margin:48px 0 18px">Grow your business</h2>
  <div class="grid g3">
    <div class="card feature">{ico('mail')}<h3>Business email</h3><div class="price">from $5<small> /user/mo</small></div><p>Zoho Mail, Google Workspace or Microsoft 365, set up for you.</p><a class="btn sm" href="email.html" style="margin-top:16px">Compare</a></div>
    <div class="card feature">{ico('layout')}<h3>Website</h3><div class="price">%%P:flash%%<small> build</small></div><p>A simple professional site with a free first-year domain on the Care plan (%%P:care%%/mo).</p><a class="btn sm" href="websites.html" style="margin-top:16px">Learn more</a></div>
    <div class="card feature">{ico('chat')}<h3>AI chat assistant</h3><div class="price">$19<small> /mo</small></div><p>Answers your website visitors 24/7 and sends you their details when they want a quote.</p><a class="btn sm" href="{MAIN}/demos/plumbing/" style="margin-top:16px">Try the demo</a></div>
    <div class="card feature">{ico('pen')}<h3>Simple logo</h3><div class="price">$75</div><p>A clean text logo you can use on your site, cards and social media.</p><a class="btn sm" href="contact.html?topic=logo" style="margin-top:16px">Ask us</a></div>
    <div class="card feature">{ico('pin')}<h3>Google Business Profile</h3><div class="price">$75</div><p>Set up and optimize your listing so you show up on Google Maps.</p><a class="btn sm" href="contact.html?topic=google-profile" style="margin-top:16px">Ask us</a></div>
    <div class="card feature">{ico('route')}<h3>Connect a site you already have</h3><div class="price">Free</div><p>Using Shopify, Wix, Squarespace or another host? We'll point your domain at it.</p><a class="btn sm" href="contact.html?topic=connect" style="margin-top:16px">Ask us</a></div>
  </div>
</div></section>
{band('Not sure what you need?', 'Tell us what your business does and we\'ll recommend the simplest setup.', 'Ask our team', 'contact.html', 'sun')}
''')

# ---------------- TRANSFER ----------------
P['transfer.html'] = (f'Transfer your domain to DataSpark Domains from {pr("com",1)} | DataSpark Domains',
 f'Move your domain from GoDaddy, Namecheap, Squarespace or any registrar for the renewal price ({pr("com",1)} for .com), including a year added to your registration. Free privacy and human help.',
f'''<section class="page-head"><div class="wrap split">
  <div><h1>Bring your domain home</h1><p class="lede">Transfer a domain to us for the renewal price of its ending ({pr('com',1)} for .com). That includes a full year added to your registration, so you lose nothing you've already paid for.</p>
  <a class="btn go" href="#start">Start a transfer</a></div>
  {img(3932728, 'Shop owner on her smartphone at the counter of her flower shop', 1000, 800, eager=True)}
</div></section>

<section><div class="wrap">
  <div class="head center"><h2>How a transfer works</h2><p>Most transfers finish in 5 to 7 days. Your website and email keep working the whole time.</p></div>
  <div class="steps">
    <div class="step"><h3>Unlock and get the code</h3><p>At your current registrar, unlock the domain and request the authorization (EPP) code. We'll show you exactly where to click.</p></div>
    <div class="step"><h3>Enter it and pay</h3><p>Type your domain and code below and pay the renewal price of your ending. That includes a full extra year.</p></div>
    <div class="step"><h3>Approve and relax</h3><p>Approve the confirmation email from your old registrar. We copy your DNS settings so nothing goes down.</p></div>
  </div>
</div></section>

<section class="tint"><div class="wrap narrow">
  <div class="head"><h2>Before you transfer</h2></div>
  <ul class="ticks">
    <li>The domain must be at least 60 days old and not transferred in the last 60 days (registry rule).</li>
    <li>It must not expire in the next 14 days. If it does, renew it first or ask us for help.</li>
    <li>The owner email on the domain must be one you can access, to approve the transfer.</li>
    <li>Transfer fees are non-refundable once the transfer has started, because the registry fee is paid.</li>
  </ul>
</div></section>

<section id="start"><div class="wrap narrow">
  <div class="head center"><h2>Start your transfer</h2><p>Pay securely by card, Apple Pay or Google Pay. We email you within one business day if we need anything.</p></div>
  <form class="card" id="tform" novalidate>
    <label for="t-domain">Domain to transfer</label><input id="t-domain" name="domain" type="text" placeholder="yourbusiness.com" required autocapitalize="off" spellcheck="false">
    <p class="small muted" id="t-price" style="margin:6px 0 0"></p>
    <label for="t-code">Authorization (EPP) code</label><input id="t-code" name="code" type="text" required autocomplete="off" spellcheck="false">
    <label for="t-name">Your name</label><input id="t-name" name="name" type="text" required autocomplete="name">
    <label for="t-email">Email</label><input id="t-email" name="email" type="email" required autocomplete="email">
    <label for="t-phone">Phone (optional)</label><input id="t-phone" name="phone" type="tel" autocomplete="tel">
    <label style="display:flex;gap:10px;align-items:flex-start;font-weight:500;margin-top:14px"><input type="checkbox" id="t-agree" required style="margin-top:3px"><span>I own this domain or am authorized to transfer it, and I agree to the <a href="terms.html" target="_blank" rel="noopener">Terms</a> and the <a href="registration-agreement.html" target="_blank" rel="noopener">Registration Agreement</a>. Transfer fees are non-refundable once the transfer starts.</span></label>
    <button class="btn go" type="submit" style="margin-top:16px">Continue to payment</button>
    <p class="small err" id="t-msg" role="status" aria-live="polite"></p>
  </form>
</div></section>
''')

# ---------------- BUNDLE: domain + email + hosting ----------------
_bl = 120 + 60 + PRICES['com'][0]
_bt = round(_bl * 0.85, 2)
P['bundle.html'] = (f'Domain, business email and hosting bundle: 15% off your first year | DataSpark Domains',
 f'Get your domain, a Zoho Mail mailbox and Business hosting in one checkout and save 15% on year one. A .com bundle is ${_bt:.2f} for the first year, then normal renewal prices.',
f"""<section class="page-head"><div class="wrap split">
  <div><h1>Everything your business needs online, in one checkout</h1><p class="lede">Your domain, professional email at that domain, and fast hosting with free SSL. Buy them together and save 15% on your first year.</p>
  <p style="margin:18px 0 22px"><span style="font:800 34px var(--display)">${_bt:.2f}</span> <span class="muted">first year with a .com <s>${_bl:.2f}</s></span></p>
  <a class="btn go" href="#start">Build my bundle</a></div>
  {img(39910848, 'Small business owner working on a laptop at her shop counter', 1000, 800, eager=True)}
</div></section>

<section><div class="wrap">
  <div class="head center"><h2>What's in the bundle</h2><p>Three things most new businesses buy separately, set up to work together from day one.</p></div>
  <div class="grid g3">
    <div class="card feature">{ico('globe')}<h3>Your domain</h3><div class="price">from {pr('xyz')}<small> first year</small></div><ul><li>Free WHOIS privacy</li><li>Any ending we sell (.com, .net, .co and more)</li><li>Registered in your name</li></ul></div>
    <div class="card feature">{ico('mail')}<h3>Business email</h3><div class="price">%%P:mailbox%%<small> /mailbox/year</small></div><ul><li>Zoho Mail at you@yourbusiness.com</li><li>Web, iPhone and Android apps</li><li>We set it up for you, DNS included</li></ul></div>
    <div class="card feature">{ico('layout')}<h3>Business hosting</h3><div class="price">%%Y:host_business%%<small> /year</small></div><ul><li>Static or WordPress hosting</li><li>Free SSL that renews itself</li><li>Free move from your old host</li></ul></div>
  </div>
  <p class="small muted" style="text-align:center;margin-top:16px">15% comes off the first payment only. After the first year, hosting and email renew yearly at the prices above and the domain renews at its normal renewal price. Cancel hosting or email any time from your portal.</p>
</div></section>

<section class="tint" id="start"><div class="wrap narrow">
  <div class="head center"><h2>Build your bundle</h2><p>Check your domain, pick your options and pay securely by card, Apple Pay or Google Pay.</p></div>
  <div id="b-paid" hidden></div>
  <form class="card" id="bform" novalidate>
    <label for="b-domain">Your domain</label>
    <div class="row" style="display:flex;gap:10px"><input id="b-domain" type="text" placeholder="yourbusiness.com" required autocapitalize="off" spellcheck="false" style="flex:1"><button class="btn" type="button" id="b-check">Check</button></div>
    <p class="small" id="b-avail" role="status" aria-live="polite" style="margin:8px 0 0"></p>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
      <div><label for="b-type">Hosting</label><select id="b-type"><option value="static">Website hosting (HTML, site builders)</option><option value="wordpress">WordPress hosting</option></select></div>
      <div><label for="b-boxes">Mailboxes</label><select id="b-boxes">{''.join(f'<option value="{n}">{n} mailbox{"es" if n > 1 else ""}</option>' for n in range(1, 11))}</select></div>
    </div>
    <label for="b-names">Email addresses you want (optional)</label><input id="b-names" type="text" placeholder="info, maria, orders">
    <div id="b-quote" hidden style="margin-top:18px"></div>
    <label for="b-name">Your name</label><input id="b-name" type="text" required autocomplete="name">
    <label for="b-biz">Business name (optional)</label><input id="b-biz" type="text" autocomplete="organization">
    <label for="b-email">Email for your account</label><input id="b-email" type="email" required autocomplete="email">
    <label for="b-phone">Phone (optional)</label><input id="b-phone" type="tel" autocomplete="tel">
    <label style="display:flex;gap:10px;align-items:flex-start;font-weight:500;margin-top:14px"><input type="checkbox" id="b-agree" required style="margin-top:3px"><span>I agree to the <a href="terms.html" target="_blank" rel="noopener">Terms</a>, the <a href="registration-agreement.html" target="_blank" rel="noopener">Registration Agreement</a> and the <a href="refund-policy.html" target="_blank" rel="noopener">Refund policy</a>. Hosting and email renew yearly until I cancel. Domain registrations are non-refundable.</span></label>
    <button class="btn go" type="submit" style="margin-top:16px">Continue to payment</button>
    <p class="small err" id="b-msg" role="status" aria-live="polite"></p>
  </form>
</div></section>

<section><div class="wrap narrow">
  <div class="head"><h2>Questions</h2></div>
  {faq([('What happens after I pay?', 'Your domain is registered right away and your hosting is switched on. Our team emails you within one business day to set up your mailboxes and connect everything.'),
        ('Can I bring a domain I already own?', 'This bundle is for a new domain. If you already own one, buy hosting and email separately, or transfer your domain to us first.'),
        ('What does it cost after the first year?', 'Hosting %%Y:host_business%%/year, email %%P:mailbox%% per mailbox per year, and the domain at its normal renewal price. No discount on renewals.'),
        ('Can I add more mailboxes later?', 'Yes. Ask in your portal and we add them at %%P:mailbox%% per mailbox per year.'),
        ('Can I cancel?', 'Cancel hosting or email any time from Billing in your portal; they stay active until the end of the year you paid for. Domain registrations are non-refundable.')])}
</div></section>
""")

# ---------------- FAQ ----------------
GROUPS = [
 ('Domains', [
  ('What is a domain name?', 'It\'s your address on the internet, like yourbusiness.com. You use it for your website and for email at your own name.'),
  ('How long does registration take?', 'Usually a few seconds after payment. You get a confirmation email with your expiry date.'),
  ('Who owns the domain?', 'You do. The domain is registered with you as the registrant, through Dynadot, an ICANN-accredited registrar.'),
  ('Why do you need my address and phone?', 'Registries require accurate owner contact details. With free WHOIS privacy, they are not shown publicly.'),
  ('Can I register for more than one year?', 'Yes, 1, 2, 3 or 5 years at checkout. Longer registrations mean fewer renewals to remember.'),
  ('What if the name I want is taken?', 'Try a different ending (.net, .us, .co), add your city or trade, or ask us to check whether the owner might sell it.'),
 ]),
 ('Billing and refunds', [
  ('How do I pay?', 'Checkout is processed securely by Stripe. You can pay with any major credit or debit card, Apple Pay or Google Pay. We never see or store your card number.'),
  ('How do I update my card or download invoices?', 'Sign in to your portal at websites.datasparktech.com/portal with the email you used at checkout, then open Billing and click Manage billing.'),
  ('Are domains refundable?', 'No. Domain registrations, renewals and transfers are non-refundable once processed, because the registry fee is paid immediately. If a registration fails, you\'re refunded automatically.'),
  ('Does my domain auto-renew?', 'No. We email you 30 and 7 days before it expires with a link to renew at the renewal price you saw when you bought it.'),
  ('What happens if I forget to renew?', 'Most domains have a short grace period after expiry where you can still renew. After that, a restoration fee may apply, and eventually the name can be released.'),
  ('Is the free domain with a website really free?', 'Yes for the first year, as long as you stay on the website plan for 12 months. If the plan is cancelled before then, the domain is billed at $30.'),
 ]),
 ('Hosting', [
  ('Do you offer VPS or dedicated servers?', 'Yes. VPS from %%P:vps_4,vps_8,vps_16%%/month, semi-dedicated from %%P:semi_l,semi_xl%%/month and dedicated servers from %%P:ded_e3,ded_d,ded_s6%%/month, plus paid SSL certificates from %%P:ssl_std,ssl_wild%%/year. See the hosting page.'),
  ('What can I host on the static plans?', 'Any site made of HTML, CSS, JavaScript and images, including exports from site builders and frameworks like Astro, Hugo, Next.js static export or Webflow. Upload a ZIP in your portal and it goes live in seconds.'),
  ('Do you host WordPress?', 'Yes. WordPress plans start at %%P:host_starter%%/month. Our team installs and sets up WordPress for you, usually within one business day, and can move your existing WordPress site for free.'),
  ('Is the free plan really free?', 'Yes. One static site on a free address, with SSL and our global network, no card needed. Connect your own domain from the Starter plan.'),
  ('Can you move my site from another host?', 'Yes, free on any paid plan. Tick "Move my existing site" at checkout or ask in your portal.'),
  ('How do I cancel or change plans?', 'From Billing in your portal. Upgrades take effect right away with a prorated charge. Cancelling keeps your plan until the end of the period you paid for.'),
 ]),
 ('Email', [
  ('Which email provider should I choose?', 'Zoho Mail for the best price, Google Workspace if you love Gmail, Microsoft 365 if your team uses Outlook and Office.'),
  ('Can you move my old emails?', 'Yes. We can migrate mail from Gmail, Outlook and most other providers when we set you up.'),
  ('Can I cancel email any time?', 'Yes, email is billed monthly with no contract. Months already paid for are not refunded.'),
 ]),
 ('Technical help', [
  ('Can you connect my domain to Shopify, Wix or Squarespace?', 'Yes, free. Tell us where your site is hosted and we\'ll set the right DNS records.'),
  ('Is SSL included?', 'Yes. Every DataSpark website (Care, Pro and Template plans) and every hosting plan gets free SSL (HTTPS) that renews automatically, so website clients never need to buy a certificate. Paid certificates are only for sites hosted somewhere else, or when you need a wildcard certificate. Most other hosts like Shopify or Squarespace also include free SSL.'),
  ('How do I move my domain away from you?', 'Email us any time after the first 60 days. We\'ll unlock it and send your transfer code at no charge.'),
  ('How fast do DNS changes work?', 'Usually within minutes, but some internet providers can take up to 24 to 48 hours to see the change.'),
 ]),
]
P['faq.html'] = ('Questions and answers | DataSpark Domains',
 'Answers about registering domains, privacy, renewals, refunds, business email, transfers and connecting your domain to a website.',
'<section class="page-head"><div class="wrap narrow"><h1>Questions &amp; answers</h1><p class="lede">Can\'t find what you need? <a href="contact.html">Ask our team</a>, we reply within one business day.</p></div></section><section style="padding-top:20px"><div class="wrap narrow">'
 + ''.join(f'<div class="faq-group"><h2>{g}</h2>{faq(items)}</div>' for g, items in GROUPS) + '</div></section>')

# ---------------- CONTACT ----------------
P['contact.html'] = ('Contact us | DataSpark Domains',
 'Questions about a domain, transfer, business email or website? Email DataSpark Domains and a real person replies within one business day.',
f'''<section class="page-head"><div class="wrap split">
  <div><h1>Talk to a real person</h1><p class="lede">Questions, transfers, premium names, email setup or help connecting your domain. We reply within 1 business day (Monday to Friday, 9am to 5pm Central), and the same day if your site is down.</p>
  <p><a href="help.html">Browse the help center</a> · <a href="https://websites.datasparktech.com/status.html">Service status</a></p>
  <p><b>Email:</b> <a href="mailto:{EMAIL}">{EMAIL}</a><br><b>Based in:</b> Texas, USA (we work with businesses everywhere)</p></div>
  <form class="card form" id="cform" novalidate>
    <input type="text" name="_hp" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
    <label for="c-name">Your name</label><input id="c-name" name="name" type="text" required autocomplete="name">
    <label for="c-email">Email</label><input id="c-email" name="email" type="email" required autocomplete="email">
    <label for="c-topic">What can we help with?</label><select id="c-topic" name="topic"><option>General question</option><option>Transfer a domain</option><option>Domain</option><option>Business email</option><option>Hosting</option><option>Premium domain quote</option><option>Connect my domain</option><option>Website</option><option>Logo or Google profile</option><option>Billing</option><option>Site is down (urgent)</option></select>
    <label for="c-domain">Domain (if any)</label><input id="c-domain" name="domain" type="text" placeholder="yourbusiness.com">
    <label for="c-msg">Message</label><textarea id="c-msg" name="msg" rows="5" required></textarea>
    <button class="btn go" type="submit" style="margin-top:16px">Send message</button>
    <p class="cmsg small" role="status" aria-live="polite" style="margin-top:10px"></p>
    <p class="small muted" style="margin-top:6px">You'll get an email with a reference number. Replies within 1 business day, Monday to Friday 9am to 5pm Central; site outages the same day. See our <a href="privacy.html">privacy policy</a>.</p>
  </form>
</div></section>
<script>(function(){{var q=new URLSearchParams(location.search),t=q.get('topic')||'',s=document.getElementById('c-topic'),m={{transfer:'Transfer a domain',premium:'Premium domain quote',connect:'Connect my domain',logo:'Logo or Google profile','google-profile':'Logo or Google profile',down:'Site is down (urgent)'}};if(t.indexOf('email')===0)s.value='Business email';else if(m[t])s.value=m[t];if(q.get('domain'))document.getElementById('c-domain').value=q.get('domain');if(t.indexOf('email-')===0)document.getElementById('c-msg').value='I\\'d like '+t.replace('email-','').replace('google','Google Workspace').replace('microsoft','Microsoft 365').replace('zoho','Zoho Mail')+' for ___ people.';}})();</script>
''')

# ---------------- REFUND ----------------
P['refund-policy.html'] = ('Refund policy | DataSpark Domains',
 'DataSpark Domains refund policy: domains are non-refundable; failed registrations are refunded automatically; new hosting plans have a 14-day money-back guarantee; email is billed monthly.',
f'''<section class="page-head"><div class="wrap narrow legal"><h1>Refund policy</h1><p class="muted">Last updated {UPDATED}</p></div></section>
<section style="padding-top:10px"><div class="wrap narrow legal">
<div class="box"><b>In short:</b> domains are non-refundable once registered, renewed or transferred. If something fails on our side, you get your money back automatically. Monthly services can be cancelled any time, and new hosting plans have a 14-day money-back guarantee.</div>
<h2>Domain registrations</h2>
<p>Domain registrations are final and non-refundable once the domain has been registered. The registry and ICANN fees are paid the moment the domain is created and cannot be recovered. Please check the spelling and extension carefully before you buy.</p>
<h2>Failed registrations</h2>
<p>If your payment goes through but the registration does not complete (for example, the name was taken seconds earlier), we refund the full amount to your original payment method automatically. Refunds usually appear within 3 to 10 business days, depending on your bank.</p>
<h2>Renewals and transfers</h2>
<p>Renewals and transfer fees are non-refundable once processed. Transfers that fail before completion (for example, because the domain was locked or the code was wrong) are refunded in full, or retried at no extra cost if you prefer.</p>
<h2>Free domain with a website plan</h2>
<p>When a domain is included free for the first year with a DataSpark website plan, and the plan is cancelled or ends before 12 months, the domain is billed at $30 for that year. The domain stays registered to you.</p>
<h2>Web hosting</h2>
<p>New paid hosting plans (website, WordPress, VPS and semi-dedicated) come with a <b>14-day money-back guarantee</b>: cancel and ask for a refund within 14 days of your first payment and we refund it in full. After 14 days, and for renewals, payments already made are not refunded, but you can cancel any time and keep your plan until the end of the period you paid for. Upgrades are charged the prorated difference; downgrades take effect as a credit on your next bill. The free plan has no charges to refund. <b>Dedicated servers and SSL certificates</b> are ordered from the provider specifically for you, so they can't be refunded once the server is provisioned or the certificate is issued.</p>
<h2>Business email</h2>
<p>Business email is billed monthly per mailbox. You can cancel any time, and you won't be charged for the following month. Months already paid for are not refunded.</p>
<h2>Websites and other services</h2>
<p>Website builds, plans and add-ons are covered by our <a href="{MAIN}/terms.html">website terms</a>. In short: if you withdraw before approving your website preview, the build fee is refunded. The AI chat assistant is billed monthly and can be cancelled any time.</p>
<h2>Chargebacks</h2>
<p>If something isn't right, please email us first. We fix most issues within one business day. Disputing a valid charge with your bank instead of contacting us may lead to the domain or service being suspended while the dispute is reviewed.</p>
<h2>How to request a refund</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> with your order number and the domain. Approved refunds go back to your original payment method.</p>
</div></section>
''')

# ---------------- PRIVACY ----------------
P['privacy.html'] = ('Privacy policy | DataSpark Domains',
 'How DataSpark Domains collects, uses, shares and protects your personal information when you register domains or buy email and website services.',
f'''<section class="page-head"><div class="wrap narrow legal"><h1>Privacy policy</h1><p class="muted">Last updated {UPDATED}</p></div></section>
<section style="padding-top:10px"><div class="wrap narrow legal">
<div class="box"><b>Our promise:</b> we collect only what we need to register your domain and provide your services. We never sell your personal information, and we don't use advertising trackers on this site.</div>
<p>This policy explains how DataSpark Tech LLC ("DataSpark", "we", "us") handles personal information on domain.datasparktech.com and when providing domain, email and related services. Our website-building services at websites.datasparktech.com are covered by the <a href="{MAIN}/privacy.html">DataSpark website privacy policy</a>.</p>

<h2>Information we collect</h2>
<ul>
<li><b>Registrant details you provide:</b> name, business name, email, phone and postal address. Domain registries and ICANN require these for every domain.</li>
<li><b>Order details:</b> the domains you search for and buy, registration length, add-ons you choose and order history.</li>
<li><b>Payment confirmation:</b> payments are processed by Stripe. We receive a payment ID, status, the last four digits and brand of your card, and your billing details, never your full card number.</li>
<li><b>Messages:</b> what you send us by email or the contact form.</li>
<li><b>Basic technical data:</b> to prevent abuse, we keep a one-way scrambled (hashed) version of your IP address with searches and orders. We do not store your raw IP address for this purpose.</li>
</ul>

<h2>How we use it</h2>
<ul>
<li>To register, renew, transfer and manage your domains, as required by the registry and ICANN rules.</li>
<li>To process payments, send receipts, renewal reminders and service messages.</li>
<li>To set up email, websites or other services you ask for.</li>
<li>To answer your questions and provide support.</li>
<li>To prevent fraud and abuse, and to meet legal obligations.</li>
<li>Occasionally, to tell you about related DataSpark services. Every such email has an unsubscribe link, and you can opt out at any time.</li>
</ul>

<h2>Who we share it with</h2>
<p>We share personal information only with providers that help us deliver your services, and only what they need:</p>
<ul>
<li><b>Dynadot, LLC</b> (our ICANN-accredited registrar) and the <b>domain registries</b>, who must receive registrant data to register your domain. ICANN rules may require registrars to escrow or disclose registration data in limited cases, such as legitimate legal requests.</li>
<li><b>Stripe</b> for payment processing and subscription billing.</li><li><b>Cloudflare</b> for hosting the static websites on our hosting plans.</li><li><b>Supabase</b> for our database, client portal and file uploads.</li>
<li><b>Zoho, Google or Microsoft</b> if you order business email from them.</li>
<li><b>Supabase</b> (secure database hosting), <b>Resend</b> (transactional email delivery) and <b>GitHub</b> (website hosting).</li>
<li>Authorities or other parties when required by law, to respond to valid legal process, or to protect the rights and safety of our customers and others.</li>
</ul>
<p>We do not sell or rent your personal information, and we do not share it for cross-context behavioral advertising.</p>

<h2>WHOIS privacy</h2>
<p>Free WHOIS privacy is enabled on every domain where the extension allows it, so your personal contact details are replaced with private contact details in public WHOIS/RDAP lookups. Some extensions, such as .us, do not allow privacy; we'll tell you before you buy one of those.</p>

<h2>Cookies and tracking</h2>
<p>This site does not use advertising or analytics cookies. Fonts are loaded from Google Fonts and images from Pexels, which may receive your IP address as part of delivering those files. Stripe sets its own cookies on its checkout page to process payments and prevent fraud.</p>

<h2>How long we keep it</h2>
<p>We keep registration and order records for as long as you have a domain or service with us, and for up to 7 years afterwards for tax, accounting and legal purposes, or longer where the law or registry rules require it. Abuse-prevention logs are kept for up to 12 months.</p>

<h2>Security</h2>
<p>Data is encrypted in transit (HTTPS) and stored with access limited to the people who need it, protected by two-step verification. No system is perfectly secure, but we take reasonable measures and will notify you as the law requires if a breach affects your information.</p>

<h2>Your rights and choices</h2>
<p>You can ask us to access, correct, delete or export your personal information, or to stop marketing emails. Some data must be kept while your domain is registered, because registries require accurate owner details. Depending on where you live (for example, California under the CCPA/CPRA, or other US states with privacy laws), you may have additional rights; we honor them for all customers. We won't treat you differently for exercising your rights.</p>
<p>To make a request, email <a href="mailto:{EMAIL}">{EMAIL}</a>. We'll verify your identity and respond within 30 days.</p>

<h2>Children</h2>
<p>Our services are for businesses and adults. We don't knowingly collect information from anyone under 16.</p>

<h2>International customers</h2>
<p>We're based in the United States, and our providers process data in the US. By using our services from outside the US, you understand your information will be processed there.</p>

<h2>Changes</h2>
<p>If we make material changes to this policy, we'll update the date above and, where appropriate, email active customers.</p>

<h2>Contact</h2>
<p>DataSpark Tech LLC, Texas, USA · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div></section>
''')

# ---------------- TERMS ----------------
P['terms.html'] = ('Terms of service: domains and hosting | DataSpark Domains',
 'Terms for domain registration, renewals, transfers, privacy and acceptable use at DataSpark Domains, a service of DataSpark Tech LLC.',
f'''<section class="page-head"><div class="wrap narrow legal"><h1>Terms of service</h1><p class="muted">Effective {UPDATED}</p></div></section>
<section style="padding-top:10px"><div class="wrap narrow legal">
<p>DataSpark Domains is a service of DataSpark Tech LLC, Texas ("we"). These terms cover domains, web hosting and related services you buy at domain.datasparktech.com. By placing an order you agree to them, to our <a href="refund-policy.html">refund policy</a> and <a href="privacy.html">privacy policy</a>.</p>
<h2>1. Who registers your domain</h2>
<p>We resell domain registrations from Global Domain Group LLC, an ICANN-accredited registrar and Dynadot affiliate. The full <a href="registration-agreement.html">registration agreement</a> applies to every domain. The domain is registered with you as the registrant. You also agree to the registrar's registration agreement and to the rules of the registry for your extension, and you acknowledge ICANN's <a href="https://www.icann.org/resources/pages/benefits-2013-09-16-en">Registrant Benefits and Responsibilities</a>.</p>
<h2>2. Accurate contact details</h2>
<p>You must provide accurate name, email, phone and address details and keep them current. Registries may suspend domains with false or outdated details, and you may be asked to verify your email.</p>
<h2>3. Price and payment</h2>
<p>The price shown at checkout is charged in full through Stripe before we register the domain. Prices may change for future renewals; the price shown when you renew is the price you pay.</p>
<h2>4. Refunds</h2>
<p>Domain registrations, renewals and transfers are non-refundable once processed. Failed registrations are refunded automatically. Full details are in the <a href="refund-policy.html">refund policy</a>.</p>
<h2>5. Free domain with a website plan</h2>
<p>When a domain is included free for the first year with a DataSpark website plan, and the plan is cancelled or ends before 12 months, the domain is billed at $30 for that year.</p>
<h2>6. Renewals and expiry</h2>
<p>Domains do not renew automatically. We email you 30 and 7 days before expiry. If you don't renew, the domain expires and may become available to others after the registry's grace period, which can carry a restoration fee.</p>
<h2>7. Transfers</h2>
<p>You can move your domain to another registrar after the first 60 days (a registry rule). We'll unlock it and provide the transfer code at no charge.</p>
<h2 id="aup">8. Acceptable use</h2>
<p>Don't use a domain or hosting plan for spam, phishing, malware, fraud, infringement, adult content involving anyone under 18, hate or harassment, cryptocurrency mining, open proxies, file-sharing of content you don't own, or anything illegal. We may suspend domains and sites used this way without notice, as required by the registrar, our hosting providers and ICANN. Report abuse to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>9. Disputes</h2>
<p>Trademark disputes over domain names are handled under ICANN's Uniform Domain-Name Dispute-Resolution Policy (UDRP). These terms are governed by the laws of the State of Texas.</p>
<h2>10. Liability</h2>
<p>Services are provided as is. To the extent the law allows, our total liability for any claim is limited to the amount you paid us for the affected service in the previous 12 months. We aren't responsible for registry, registrar or third-party outages outside our control.</p>
<h2 id="hosting">11. Web hosting plans</h2>
<p><b>Plans and billing.</b> Hosting plans (Free, Starter, Business and Pro) are billed monthly or yearly in advance through Stripe and renew automatically until cancelled. Yearly plans are priced at 10 times the monthly price. Prices may change with 30 days' notice by email.</p>
<p><b>Cancelling.</b> You can cancel any time from Billing in your portal. Your plan stays active until the end of the period you've paid for, then ends. Static sites are taken offline 7 days after a plan ends; download anything you need before then. WordPress accounts are closed 7 days after the plan ends, and backups are not kept after closure.</p>
<p><b>Money-back guarantee.</b> New paid hosting plans can be refunded in full within 14 days of the first payment, except dedicated servers once provisioned and SSL certificates once issued. After that, payments already made are not refunded, except where the law requires. See the <a href="refund-policy.html">refund policy</a>.</p>
<p><b>Static hosting.</b> Static plans host HTML, CSS, JavaScript, images and other files you upload, on Cloudflare's global network. Server-side code (PHP, databases) is not supported on static plans. Upload size and file limits depend on your plan and are shown on the <a href="hosting.html">hosting page</a>. "Unmetered" bandwidth is for normal website traffic; we may contact you or limit a site that disrupts the service for others.</p>
<p><b>Servers and certificates.</b> VPS, semi-dedicated and dedicated servers and paid SSL certificates are provided through our hosting partner and set up by our team. Servers are unmanaged unless your plan says otherwise: you're responsible for the software, security updates and backups on your server.</p>
<p><b>WordPress hosting.</b> WordPress plans are provided through our hosting partner and set up by our team, usually within one business day. You're responsible for your WordPress content, themes and plugins, including keeping them updated, unless your plan says otherwise.</p>
<p><b>Your content.</b> You keep ownership of everything you upload. You're responsible for having the rights to it and for keeping your own copy. You give us permission to store and serve it to provide the service.</p>
<p><b>Free plan.</b> The free plan hosts one static site on a free address and doesn't include a custom domain. We may remove free sites that are inactive for 12 months (with an email first) or that break these terms.</p>
<p><b>Site moves.</b> Free site moves on paid plans cover copying an existing site to our hosting as it is. Redesigns, rebuilds and fixing broken sites are quoted separately.</p>
<p><b>Availability.</b> We aim for high availability but don't guarantee uninterrupted service. Planned maintenance and outages at our providers can happen.</p>
<h2>Contact</h2>
<p><a href="mailto:{EMAIL}">{EMAIL}</a> · DataSpark Tech LLC, Texas, USA</p>
</div></section>
''')

# ---------------- REGISTRATION AGREEMENT ----------------
P['registration-agreement.html'] = ('Domain registration agreement | DataSpark Domains',
 'The agreement that applies when you register, renew or transfer a domain name through DataSpark Domains, including registrar details and ICANN registrant rights.',
f'''<section class="page-head"><div class="wrap narrow legal"><h1>Domain registration agreement</h1><p class="muted">Effective {UPDATED}</p></div></section>
<section style="padding-top:10px"><div class="wrap narrow legal">
<p>This agreement applies when you register, renew or transfer in a domain name through DataSpark Domains, a service of DataSpark Tech LLC, Texas ("we", "us"). "You" means the registrant: the person or business the domain is registered to. It works together with our <a href="terms.html">terms of service</a>, <a href="refund-policy.html">refund policy</a> and <a href="privacy.html">privacy policy</a>.</p>
<h2>1. Who the registrar is</h2>
<p>We are a reseller. Domains you buy through us are registered by <b>Global Domain Group LLC</b>, an ICANN-accredited registrar and affiliate of Dynadot (the "registrar"). You can confirm the sponsoring registrar of any domain with a public lookup at <a href="https://lookup.icann.org/" rel="noopener">lookup.icann.org</a>. We will also tell you the sponsoring registrar of your domain whenever you ask.</p>
<p>By registering a domain through us you also agree to the registrar's registration agreement and terms of use, published at <a href="https://www.dynadot.com/registration-agreement" rel="noopener">dynadot.com/registration-agreement</a> and <a href="https://www.dynadot.com/terms-of-use" rel="noopener">dynadot.com/terms-of-use</a>, and to the policies of the registry that runs your extension (for example Verisign for .com). Those terms are part of this agreement. We are not ICANN-accredited ourselves.</p>
<h2>2. Your rights and responsibilities as a registrant</h2>
<p>ICANN publishes what every registrant is entitled to and responsible for. Please read:</p>
<ul>
<li><a href="http://www.icann.org/en/registrars/registrant-rights-responsibilities-en.htm" rel="noopener">ICANN registrant educational information</a></li>
<li><a href="https://www.icann.org/resources/pages/approved-with-specs-2013-09-17-en#registrant" rel="noopener">Registrants' Benefits and Responsibilities</a></li>
</ul>
<h2>3. Accurate contact details (WHOIS)</h2>
<p>You must give accurate and complete name, postal address, email and phone details for the registrant, and update them within 7 days of any change. ICANN rules require the registrar to verify the registrant email; if you don't confirm it within 15 days the domain can be suspended until you do. Giving false details on purpose, or not answering an inquiry about your details within 15 days, is a material breach and can lead to the domain being suspended or cancelled.</p>
<p>If you register a domain for someone else (for example, a client), you are still the registrant unless you list them, and you accept responsibility for any harm caused by wrongful use of the domain unless you promptly disclose the actual user's contact details to a party who gives reasonable evidence of harm.</p>
<h2>4. Privacy, WHOIS publication and data use</h2>
<p>To register a domain we must share your contact details with the registrar and the registry. They may be published in the public registration data directory (WHOIS / RDAP) to the extent the registry's rules and applicable law require. Where offered, we include free WHOIS privacy, which replaces your public details with the registrar's privacy service. Privacy services follow ICANN's <a href="https://www.icann.org/resources/pages/approved-with-specs-2013-09-17-en#privacy-proxy" rel="noopener">privacy and proxy specification</a>; the provider may reveal your details when required by law, by a court or by ICANN policy, or in response to a credible report of abuse or infringement.</p>
<p>We, the registrar and the registry use your details to register and manage the domain, to send renewal and account notices, to resolve disputes, and to meet legal and ICANN obligations. Your details may be held in escrow by an ICANN-approved provider so your registration can be restored if the registrar stops operating. You can see and correct your details in your portal. More is in our <a href="privacy.html">privacy policy</a>.</p>
<h2 id="renew">5. Term, renewal and expiry</h2>
<p>A domain is registered for the number of years you pay for. Renewal reminders go to the registrant email about one month and one week before expiry, and again within 5 days after expiry. If you turn on auto-renew in your portal, we charge your saved card about 14 days before expiry. If a domain isn't renewed, it stops resolving shortly after expiry; most extensions then allow renewal at the normal price during a grace period of up to about 30 days, followed by a redemption period in which restoring the domain costs an extra fee. After that the domain may be deleted and become available to anyone. Exact periods and fees depend on the extension.</p>
<h2>6. Transfers</h2>
<p>Transfers follow ICANN's <a href="https://www.icann.org/resources/pages/transfer-policy-2016-06-01-en" rel="noopener">Transfer Policy</a>. To transfer a domain in, it must be unlocked at the current provider, be more than 60 days past registration or a previous transfer, and you must give us the authorization (EPP) code. A transfer in adds one year to the registration. You can transfer a domain away from us at any time, subject to the same 60-day rules; request the code from your portal or by email. After certain contact changes the registrar may apply a 60-day transfer lock unless you opted out.</p>
<h2>7. Disputes</h2>
<p>You agree to be bound by ICANN's <a href="https://www.icann.org/resources/pages/policy-2012-02-25-en" rel="noopener">Uniform Domain Name Dispute Resolution Policy (UDRP)</a> and, where it applies, the Uniform Rapid Suspension system. If a dispute is brought against your domain, the domain may be locked until it is resolved, and the registrar will carry out the decision of the dispute provider or a court.</p>
<h2>8. Acceptable use and suspension</h2>
<p>You may not use a domain for spam, phishing, malware, fraud, infringement of others' rights, or anything illegal. We or the registrar may suspend, lock, transfer or cancel a domain to follow the law, a court order, a dispute decision or registry rules, to fix a mistake in registration, or to stop abuse. Report abuse on our <a href="abuse.html">abuse page</a>.</p>
<h2>9. Changes and fees</h2>
<p>Prices can change for future renewals. The registrar and registries can change their policies, and those changes apply to your domain. We'll post material changes to this agreement here and update the date above.</p>
<h2>10. Liability</h2>
<p>Liability limits in our <a href="terms.html">terms of service</a> apply. Neither we nor the registrar are liable for registry or third-party outages, or for losses caused by your failure to keep your details current or to renew on time.</p>
<h2>Contact</h2>
<p>Questions about your registration: <a href="mailto:{EMAIL}">{EMAIL}</a>. We reply within 1 business day.</p>
</div></section>
''')

# ---------------- ABUSE ----------------
P['abuse.html'] = ('Report abuse, phishing or copyright infringement | DataSpark Domains',
 'How to report spam, phishing, malware, illegal content or copyright infringement involving a domain or website we register or host.',
f'''<section class="page-head"><div class="wrap narrow legal"><h1>Report abuse</h1><p class="lede">Tell us about spam, phishing, malware, fraud, illegal content or copyright infringement involving a domain we register or a site we host.</p></div></section>
<section style="padding-top:10px"><div class="wrap narrow legal">
<h2>How to report</h2>
<p>Email <a href="mailto:{EMAIL}?subject=Abuse%20report">{EMAIL}</a> with "Abuse report" in the subject. Please include:</p>
<ul><li>the domain name or full web address</li><li>what kind of abuse it is (phishing, malware, spam, fraud, infringement or other)</li><li>evidence such as screenshots, email headers or links</li><li>your name and how to reach you</li></ul>
<p>We acknowledge abuse reports within 1 business day and act on clear phishing or malware the same day where we can. We may suspend a domain or site, ask the owner to fix the problem, or pass the report to the registrar, Global Domain Group LLC (a Dynadot affiliate), which also accepts reports at <a href="mailto:abuse@dynadot.com">abuse@dynadot.com</a>.</p>
<h2>Copyright notices (DMCA)</h2>
<p>If content on a site we host infringes your copyright, send a notice to <a href="mailto:{EMAIL}?subject=DMCA%20notice">{EMAIL}</a> containing:</p>
<ol><li>your physical or electronic signature;</li><li>the copyrighted work you say is infringed;</li><li>the web address of the material you want removed;</li><li>your address, phone and email;</li><li>a statement that you believe in good faith the use isn't authorized by the owner, its agent or the law; and</li><li>a statement, under penalty of perjury, that your notice is accurate and you are the owner or authorized to act for the owner.</li></ol>
<p>We remove or disable access to material that is the subject of a valid notice and tell the site owner, who can send a counter-notice. We end the accounts of repeat infringers. Domain-name disputes (someone registered a name that matches your trademark) go through ICANN's <a href="https://www.icann.org/resources/pages/policy-2012-02-25-en" rel="noopener">UDRP</a>, not this process.</p>
<h2>Requests for registrant contact details</h2>
<p>If you have reasonable evidence that a domain registered through us is causing you harm, you can ask for the registrant's contact details. Send the evidence to {EMAIL}; we review requests and respond within 7 days.</p>
<h2>Law enforcement</h2>
<p>Law enforcement requests can be sent to the same address. Please include your agency, case reference and the legal basis for the request.</p>
</div></section>
''')

# ---------------- HELP CENTER ----------------
PORTAL = 'https://websites.datasparktech.com/portal/#domains'
HELP = [
 ('Getting started', 'start', [
  ('Sign in to your portal', f'Go to <a href="{PORTAL}">websites.datasparktech.com/portal</a> and enter the email you used at checkout. We email you a one-time sign-in link; there is no password to remember. Everything you buy from DataSpark (domains, hosting, email, websites) shows up there.'),
  ('Find a domain you bought', 'In the portal, open <b>Domains</b>. Each domain shows its expiry date, auto-renew status and a <b>Manage</b> button. If a domain is missing, make sure you signed in with the same email used at checkout, or <a href="contact.html">send us a ticket</a>.'),
 ]),
 ('Domains', 'domains', [
  ('Point my domain to a website', 'Open <b>Domains → Manage → DNS</b>. To use a site we host, choose our hosting and we add the records for you. For another host, add the records they give you: usually an <b>A record</b> for <code>@</code> with their IP address and a <b>CNAME</b> for <code>www</code>. Changes usually work within an hour and can take up to 48 hours worldwide.'),
  ('Use my own nameservers', 'If your website or email provider asks you to change nameservers (for example Cloudflare), open <b>Domains → Manage → Nameservers</b> and enter at least two. While custom nameservers are set, DNS records, URL forwarding and email forwarding are managed at that provider, not in our portal.'),
  ('Forward my domain to another web address', 'Open <b>Domains → Manage → URL forwarding</b>, enter the full address (for example <code>https://facebook.com/yourbusiness</code>) and save. Choose permanent (301) if the move is for good, or temporary (302) if it isn\'t.'),
  ('Forward email to my existing inbox', 'Open <b>Domains → Manage → Email forwarding</b>. Add up to 10 addresses such as <code>hello@yourbusiness.com</code> and the inbox each should go to, like your Gmail. Forwarding is free and only receives mail; to send as your domain, add <a href="email.html">business email</a>.'),
  ('Turn auto-renew on or off', 'Open <b>Domains → Manage</b> and tick <b>Auto-renew</b>. The first time, we ask you to save a card with Stripe (nothing is charged then). We charge the renewal price about 14 days before expiry and email you a receipt. Untick it any time to stop.'),
  ('What happens if my domain expires', 'It stops working shortly after the expiry date. Most extensions can still be renewed at the normal price for up to about 30 days, then there is a redemption period where restoring costs extra. After that anyone can register it. See the <a href="registration-agreement.html#renew">registration agreement</a> for details.'),
  ('Keep my personal details private', 'WHOIS privacy is included free on extensions that allow it and is turned on automatically, so your name, address and phone are hidden from public lookups. Your details still need to be accurate, because the registrar must be able to reach you.'),
 ]),
 ('Transfers', 'transfers', [
  ('Transfer a domain to DataSpark', 'At your current provider, unlock the domain and copy its authorization (EPP) code. Then start the transfer on our <a href="transfer.html#start">transfer page</a>. You pay one year of renewal, which is added to your domain. Approve the confirmation email if your old provider sends one; most transfers finish in 5 to 7 days.'),
  ('Why a transfer can fail', 'Common reasons: the domain is still locked, the code is wrong or expired, the domain was registered or transferred in the last 60 days, or it has expired. If a transfer fails we retry for free or refund you, whichever you prefer.'),
  ('Transfer a domain away from us', 'Open <b>Domains → Manage → Transfer out</b> to unlock the domain and get its code, then give the code to your new provider. Domains can\'t move in the first 60 days after registration or a previous transfer.'),
 ]),
 ('Email and hosting', 'hosting', [
  ('Set up business email', 'After you order <a href="email.html">business email</a>, we add the mail (MX) records to your domain for you and email you the sign-in details. If your domain uses outside nameservers, we send you the records to add there.'),
  ('Upload or move my website', 'On paid <a href="hosting.html">hosting plans</a> we move an existing site for you free. Order a plan, then reply to the welcome email with your current host or a download of your site. Static sites can also be uploaded from your portal.'),
  ('My site is down', 'First check our <a href="https://websites.datasparktech.com/status.html">status page</a>. If everything there is up, <a href="contact.html?topic=down">send a ticket</a> and pick <b>Site is down (urgent)</b>; outages are handled the same day.'),
 ]),
 ('Billing', 'billing', [
  ('Get a receipt or update my card', 'Stripe emails a receipt for every payment. To change the card on a plan, open <b>Billing</b> in your portal. To change the card used for domain auto-renew, turn auto-renew off and on again and save the new card.'),
  ('Refunds', 'Domains are non-refundable once registered, renewed or transferred. Failed orders are refunded automatically. New paid hosting plans have a 14-day money-back guarantee. Full details are in our <a href="refund-policy.html">refund policy</a>.'),
  ('Promo codes', 'If you have a promo code, enter it on the Stripe checkout page by choosing <b>Add promotion code</b>.'),
 ]),
]
P['help.html'] = ('Help center | DataSpark Domains',
 'Step-by-step help for domains, DNS, transfers, forwarding, auto-renew, email, hosting and billing at DataSpark.',
'<section class="page-head"><div class="wrap narrow"><h1>Help center</h1><p class="lede">Short answers for the things people ask most. Still stuck? <a href="contact.html">Send us a ticket</a> and a real person replies within 1 business day (Monday to Friday, 9am to 5pm Central). Site outages are handled the same day.</p>'
 + '<label for="hq" class="sr">Search help</label><input id="hq" type="search" placeholder="Search help, for example: forwarding" style="width:100%;margin-top:18px;padding:14px 16px;border-radius:12px;border:1px solid #cfd6e4;font:inherit">'
 + '<p class="small muted" style="margin-top:12px">' + ' · '.join(f'<a href="#{a}">{g}</a>' for g, a, _ in HELP) + '</p></div></section>'
 + '<section style="padding-top:10px"><div class="wrap narrow" id="helpwrap">'
 + ''.join(f'<div class="faq-group" id="{a}"><h2>{g}</h2>{faq(items)}</div>' for g, a, items in HELP)
 + '<p id="hnone" class="muted" hidden>Nothing matched. <a href="contact.html">Ask us instead</a>.</p></div></section>'
 + "<script>(function(){var q=document.getElementById('hq'),w=document.getElementById('helpwrap'),n=document.getElementById('hnone');q.addEventListener('input',function(){var t=q.value.toLowerCase().trim(),any=false;w.querySelectorAll('.faq-group').forEach(function(g){var vis=0;g.querySelectorAll('details').forEach(function(d){var m=!t||d.textContent.toLowerCase().indexOf(t)>-1;d.hidden=!m;if(m)vis++;if(t&&m)d.open=true;});g.hidden=!vis;if(vis)any=true;});n.hidden=any;});})();</script>")

# ---------------- NAME GENERATOR ----------------
P['domain-name-generator.html'] = ('Free domain name generator for small businesses | DataSpark Domains',
 'Type what your business does and get available domain name ideas instantly, with prices. Add the ones you like to your cart.',
f"""<section class="page-head"><div class="wrap narrow"><h1>Domain name generator</h1><p class="lede">Tell us what your business does. We'll suggest names and check which are free right now.</p>
<form id="genform" class="search big" style="margin-top:22px" autocomplete="off"><label class="sr" for="g-q">Business name or keywords</label>
<input id="g-q" type="text" placeholder="e.g. smith plumbing, dallas bakery" required maxlength="60"><button class="btn go" type="submit">Find names</button></form>
<div class="row" style="gap:10px;margin-top:12px;flex-wrap:wrap"><label class="small"><input type="checkbox" id="g-city"> Add my city</label><input id="g-cityname" type="text" placeholder="City (optional)" style="max-width:200px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;font:inherit"></div>
</div></section>
<section style="padding-top:10px"><div class="wrap narrow"><div id="genres" aria-live="polite"></div>
<p class="small muted" style="margin-top:18px">Tips: shorter is easier to remember. Avoid hyphens and numbers. A .com is best if you can get it; .co, .net and .us are great backups. Every domain includes free WHOIS privacy.</p></div></section>""")

P['404.html'] = ('Page not found | DataSpark Domains', 'This page does not exist.',
 f'<section class="page-head" style="padding:100px 0"><div class="wrap narrow"><h1>That page wandered off.</h1><p class="lede">But your perfect domain might still be available.</p><div style="margin-top:24px">{search_box()}</div></div></section>')

SEO_TITLES = {
 'index.html': 'Cheap .com Domains, Business Email & Web Hosting | DataSpark',
 'domains.html': f'Domain Name Search & Registration from {pr("xyz")} | DataSpark',
 'email.html': 'Business Email on Your Domain: Zoho, Google, Microsoft 365',
 'hosting.html': 'Cheap Web Hosting with Free SSL, from $0 | DataSpark Domains',
 'transfer.html': 'Transfer Your Domain to DataSpark | Domain Transfer',
 'bundle.html': 'Domain + Business Email + Hosting Bundle: 15% Off Year 1',
 'services.html': 'Domain, Email, Hosting & Website Services | DataSpark',
 'templates.html': 'Small Business Website Templates: Free & Premium',
 'domain-name-generator.html': 'Free Domain Name Generator for Small Business | DataSpark',
 'websites.html': '$99 Small Business Website + Free First-Year Domain',
}
CHECKOUT_PAGES = {'index.html', 'domains.html', 'transfer.html', 'domain-name-generator.html'}  # bundle.html runs its own return flow
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'legal_domains.py')).read())
for name, (title, desc, body, *_) in P.items():
    with open(os.path.join(ROOT, name), 'w') as f:
        f.write(fill_prices(layout(name, title, desc, body, checkout=name in CHECKOUT_PAGES)))

pages = [p for p in P if p != '404.html']
with open(os.path.join(ROOT, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}/{"" if p == "index.html" else p}</loc></url>' for p in pages) + '</urlset>\n')
print('Built', len(P), 'pages')
