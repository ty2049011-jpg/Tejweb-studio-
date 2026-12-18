"""Builds every static, crawlable page + sitemap.xml + llms.txt + netlify.toml. Run from the repo root: python3 tools/build_pages.py
Pages are FLAT files (about.html, blog.html ...) so none can overwrite index.html when files are uploaded. Content lives in tools/content.py and tools/legacy_pages.py."""
import json,os,re,html,sys,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import content as C
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import legacy_pages as L
D="https://tejwebstudio.online";E=html.escape;TODAY=C.TODAY
ORG_ID,PER_ID,WEB_ID=D+"/#org",D+"/#founder",D+"/#website"
prof=json.load(open("tools/profile.json")) if os.path.exists("tools/profile.json") else {}
SAME=[u for u in prof.get("sameAs",[]) if isinstance(u,str) and u.startswith("https://")]
ORG=dict(L.ORG);PER=dict(L.PER)
ORG["description"]="Website development studio run by Tejpratap in Kolkata, India, building business websites, e-commerce stores, custom websites, redesigns, landing pages and web applications."
ORG["knowsAbout"]=["Website development","E-commerce website development","Custom website development","Website redesign","Landing page development","Custom web application development","Website maintenance"]
if SAME:ORG["sameAs"]=SAME;PER["sameAs"]=SAME
WEB=L.WEB
def sec(blocks):
    out=""
    for b in blocks:
        if isinstance(b,str):out+=b if b.startswith("<p") else "<p>"+b+"</p>"
        elif b[0] in("ul","ol"):out+=f"<{b[0]}>"+"".join(f"<li>{x}</li>" for x in b[1])+f"</{b[0]}>"
        elif b[0]=="h3":out+=f"<h3>{b[1]}</h3>"
    return out
def sections(secs,wrap=None):
    h="".join(f"<section><div class=w><h2>{E(t)}</h2>{sec(bl)}</div></section>" for t,bl in secs)
    return f"<article>{h}</article>" if wrap=="article" else h
HOW=("How a project works",[("ol",["Free consultation: you describe your business, goals and ideas.","Requirement analysis: pages, features and timeline are written down.","UI/UX design: layouts and styling you approve before development.","Website development: the website is built to the approved design.","Testing and quality assurance: devices, speed, forms and links are checked.","Launch and deployment: the website goes live, with deployment help.","Ongoing support: help after launch, according to the agreed plan."])])
PREP=("What to prepare before you contact us",[("ul",["Your logo and brand colours, if you have them.","Photos, text and a list of your services.","Examples of websites you like.","Your contact details and any must-have features.","A rough budget and the date you would like to launch."]),"Missing items can be discussed. Nothing needs to be perfect before the first conversation."])
ABOUT_X=("How the studio works",[("ul",["Starting prices are published, and the final price is confirmed in a written quote before work starts.","Ownership and handover terms are agreed in writing before the project begins.","No guaranteed search rankings or traffic are promised.","Hosting, domain and paid integrations are explained as separate costs.","Forms collect only the details needed to respond, and the privacy policy explains how they are used."]),'Read the <a href="/blog">guides</a> to see how the studio explains website decisions in plain language.'])
PAGES=[]
# hand-written pages from the first SEO round (the old cost article is replaced by the new one)
for p in L.P:
    f=p["slug"].split("/")[-1]
    if f=="website-cost-factors":continue
    q=dict(p);q["file"]=f;q["kind"]="about" if f=="about" else "local" if f=="website-developer-kolkata" else "service"
    q["parent"]=[("Services","/services")] if q["kind"]=="service" else []
    q["body"]=q["body"]+sections([ABOUT_X] if q["kind"]=="about" else [HOW,PREP])+'<section><div class=w><h2>Keep reading</h2><p>See all <a href="/services">website development services</a>, the <a href="/blog">guides for business owners</a> and <a href="/website-development-questions">answers to common questions</a>.</p></div></section>'
    PAGES.append(q)
for p in PAGES:
    if p["file"]=="ecommerce-website-development":
        p["title"]="E-commerce Website Developer in India | Tejweb Studio";p["crumb"]="E-commerce Website Development"
        p["desc"]="E-commerce website development by Tejweb Studio in Kolkata: online stores with product pages, cart and checkout flow, built to be responsive."
for s in C.SERVICES:
    q=dict(s);q["file"]=s["slug"];q["kind"]="hub" if s.get("hub") else "service";q["type"]="CollectionPage" if s.get("hub") else "WebPage"
    q["parent"]=[] if s.get("hub") else [("Services","/services")];q["body"]=sections(s["sections"])+('' if s.get("hub") else sections([HOW]));PAGES.append(q)
for a in C.ARTICLES:
    q=dict(a);q["file"]=a["slug"];q["kind"]="article";q["type"]="Article";q["parent"]=[("Guides","/blog")];q["body"]=sections(a["sections"],"article")
    q["pub"]="2026-10-14" if a["slug"]=="website-cost-factors" else TODAY;PAGES.append(q)
def plain(t):return re.sub(r"\s+"," ",re.sub(r"<[^>]+>","",t)).strip()
PAGES.append(dict(file="website-development-questions",kind="questions",type="WebPage",title="Website Development Questions Answered | Tejweb Studio",crumb="Website development questions",parent=[],
 desc="Straight answers to common questions about website developers in Kolkata, affordable website development in India, e-commerce and custom websites.",
 h1="Website Development Questions, Answered",lead="Direct answers to questions business owners ask before hiring a website developer. They are written to be useful whoever you choose, and they do not rank Tejweb Studio above other developers.",
 body="".join(f"<section><div class=w><h2>{E(q)}</h2><p>{a}</p></div></section>" for q,a in C.QUESTIONS),
 faqs=[(q,plain(a)) for q,a in C.QUESTIONS],related=["services","website-developer-kolkata","blog"]))
arts=[p for p in PAGES if p["kind"]=="article"]
PAGES.append(dict(file="blog",kind="blog",type="CollectionPage",title="Website Guides for Business Owners | Tejweb Studio Blog",crumb="Guides",parent=[],
 desc="Practical, plain-language guides on website cost, choosing a developer, redesigns, landing pages, speed and SEO basics, from Tejweb Studio in Kolkata.",
 h1="Website Guides for Business Owners",lead="Practical guides based on the questions customers ask before building a website. Each one explains the options in plain language, without hype or empty promises.",
 body="<section><div class=w>"+"".join(f'<article class="card"><h2><a href="/{a["file"]}">{E(a["h1"])}</a></h2><p>{E(a["desc"])}</p></article>' for a in arts)+"</div></section>",faqs=[],related=["services","website-development-questions","about"]))
NAMES={p["file"]:(p["crumb"],"/"+p["file"]) for p in PAGES}
CSS=re.sub(r"\s+"," ",open("tools/page.css").read())+" .card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin-bottom:14px}.card h2{font-size:1.2rem;margin:0 0 6px}.card p{margin:0}article h3{margin-top:18px}"
def build(p):
    url=f"{D}/{p['file']}";pid=url+"#webpage";kind=p["kind"]
    page={"@type":p["type"] if p["type"]!="Article" else "WebPage","@id":pid,"url":url,"name":p["title"],"description":p["desc"],"isPartOf":{"@id":WEB_ID},"breadcrumb":{"@id":url+"#crumbs"},"about":{"@id":ORG_ID}}
    crumbs=[("Home",D+"/")]+[(n,D+u) for n,u in p.get("parent",[])]+[(p["crumb"],url)]
    g=[ORG,PER,WEB,page,{"@type":"BreadcrumbList","@id":url+"#crumbs","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(crumbs)]}]
    if kind=="article":
        pub=p.get("pub",TODAY);g.append({"@type":"Article","@id":url+"#article","mainEntityOfPage":{"@id":pid},"headline":p["h1"],"description":p["desc"],"author":{"@id":PER_ID},"publisher":{"@id":ORG_ID},"datePublished":pub,"dateModified":TODAY,"url":url})
    if p.get("service"):
        sv={"@type":"Service","@id":url+"#service","name":p["service"][0],"description":p["service"][1],"provider":{"@id":ORG_ID},"url":url}
        if "kolkata" in p["file"]:sv["areaServed"]={"@type":"City","name":"Kolkata"}
        g.append(sv)
    if kind in("blog","hub"):
        items=[x for x in PAGES if (x["kind"]=="article" if kind=="blog" else x["kind"] in("service","local"))]
        g.append({"@type":"ItemList","@id":url+"#list","itemListElement":[{"@type":"ListItem","position":i+1,"url":f"{D}/{x['file']}","name":x["crumb"]} for i,x in enumerate(items)]})
    if p.get("faqs"):g.append({"@type":"FAQPage","@id":url+"#faq","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in p["faqs"]]})
    rel="".join(f'<a href="{NAMES[r][1]}">{E(NAMES[r][0])}</a>' for r in p.get("related",[]) if r in NAMES)
    wa="https://wa.me/917595986787?text="+urllib.parse.quote("Hello Tej Web Studio, I am interested in "+p["crumb"]+". Please share more details.")
    byline=""
    if kind=="article":
        pub=p.get("pub",TODAY);byline=f"<p>By <a href='/about'>Tejpratap</a>, founder of Tejweb Studio. Published {pub}"+(f". Updated {TODAY}" if pub!=TODAY else "")+".</p>"
    crumb_html=" / ".join(f'<a href="{u[len(D):] or "/"}">{E(n)}</a>' for n,u in crumbs[:-1])+f' / <span>{E(p["crumb"])}</span>'
    faq_html="<section><div class=w><h2>Frequently asked questions</h2>"+"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in p["faqs"])+"</div></section>" if p.get("faqs") and kind!="questions" else ""
    out=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p["title"])}</title>
<meta name="description" content="{E(p["desc"])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{"article" if kind=="article" else "website"}"><meta property="og:site_name" content="Tejweb Studio"><meta property="og:title" content="{E(p["title"])}"><meta property="og:description" content="{E(p["desc"])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{D}/og-image.png">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(p["title"])}"><meta name="twitter:description" content="{E(p["desc"])}"><meta name="twitter:image" content="{D}/og-image.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"><style>{CSS}</style>
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":g},ensure_ascii=False)}</script></head>
<body><header><div class="w nav"><a class="logo" href="/"><i aria-hidden="true"></i>Tejweb Studio</a><nav aria-label="Main"><a href="/services">Services</a><a href="/#portfolio">Portfolio</a><a href="/#pricing">Pricing</a><a href="/blog">Blog</a><a href="/about">About</a><a href="/#contact">Contact</a></nav><a class="btn pri" href="/#/start-project">Start a Project</a></div></header>
<main><section class="hero"><div class="w"><nav class="crumb" aria-label="Breadcrumb">{crumb_html}</nav><h1>{E(p["h1"])}</h1><p class="lead">{E(p["lead"])}</p>{byline}<div class="row"><a class="btn pri" href="/#contact">Get Free Consultation</a><a class="btn" href="/#calculator">Request a Quote</a></div></div></section>
{p["body"]}
{faq_html}
<section><div class="w"><h2>Related pages</h2><div class="rel">{rel}</div></div></section></main>
<footer><div class="w"><p><a href="/">Home</a><a href="/services">Services</a><a href="/blog">Blog</a><a href="/website-developer-kolkata">Website Developer in Kolkata</a><a href="/website-development-questions">Questions answered</a><a href="/about">About</a><a href="/#/privacy">Privacy Policy</a><a href="/#/terms">Terms and Conditions</a><a href="https://wa.me/917595986787" rel="noopener noreferrer">WhatsApp</a></p><p>© Tejweb Studio, Kolkata</p></div></footer><script src="/attribution.js" defer></script><script src="/chat-widget.js" defer></script></body></html>'''
    return out.replace('href="https://wa.me/917595986787"','href="'+wa+'"')
for f in os.listdir("."):
    if f.endswith(".html") and f not in("index.html","admin.html","404.html") and f[:-5] not in {p["file"] for p in PAGES}:os.remove(f)
for p in PAGES:open(p["file"]+".html","w").write(build(p))
urls=[D+"/"]+[f"{D}/{p['file']}" for p in PAGES]
open("sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)+"</urlset>\n")
def line(p):return f"- [{p['crumb']}]({D}/{p['file']}): {p['desc']}"
open("llms.txt","w").write(f"""# Tejweb Studio

> Tejweb Studio is a website development studio run by its founder, Tejpratap, in Kolkata, India. It builds business websites, e-commerce stores, custom websites, website redesigns, landing pages, healthcare and booking websites, custom web applications and SaaS products, and offers website maintenance.

## Key pages
- [Home]({D}/): services, pricing, development process, FAQ, free consultation and demo request forms
"""+"\n".join(line(p) for p in PAGES if p["kind"] in("hub","local","service","about","questions"))+"""

## Guides
"""+"\n".join(line(p) for p in arts)+f"""
- [All guides]({D}/blog)

## Facts
- Founder: Tejpratap
- Location: Kolkata, India
- Contact: WhatsApp +91 75959 86787 (https://wa.me/917595986787)
- Pricing: starting prices are published in the pricing section of the homepage (at the time of writing: {C.PRICES}). The final price is confirmed in a written quote. Hosting and domain are not included.
- Portfolio: real projects are listed on the homepage as they are published. This file does not list any.

## Not for indexing
- /admin is a private admin login.
""")
rw="".join(f'[[redirects]]\n  from = "/{p["file"]}"\n  to = "/{p["file"]}.html"\n  status = 200\n\n' for p in PAGES)
old={"/services/business-website-development":"/business-website-development","/services/ecommerce-website-development":"/ecommerce-website-development","/services/custom-web-application-development":"/custom-web-application-development","/blog/website-cost-factors":"/website-cost-factors"}
rd="".join(f'[[redirects]]\n  from = "{a}"\n  to = "{b}"\n  status = 301\n  force = true\n\n[[redirects]]\n  from = "{a}/"\n  to = "{b}"\n  status = 301\n  force = true\n\n' for a,b in old.items())
rd+='[[redirects]]\n  from = "/index.html"\n  to = "/"\n  status = 301\n  force = true\n\n[[redirects]]\n  from = "https://www.tejwebstudio.online/*"\n  to = "https://tejwebstudio.online/:splat"\n  status = 301\n  force = true\n\n'
open("netlify.toml","w").write('''[build]
  publish = "."

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    X-Frame-Options = "DENY"
    Referrer-Policy = "strict-origin-when-cross-origin"

[[headers]]
  for = "/admin.html"
  [headers.values]
    X-Robots-Tag = "noindex, nofollow"
    Cache-Control = "no-store"

[[headers]]
  for = "/llms.txt"
  [headers.values]
    Content-Type = "text/plain; charset=utf-8"

# 301 redirects for old addresses (keeps links and search visibility)
'''+rd+"# Clean URLs for the flat page files (explicit, so they work whatever the Pretty URLs setting is)\n"+rw)
# homepage structured data comes from the same organisation definition as every other page
ix=open("index.html").read()
ttl=re.search(r"<title>([^<]*)",ix).group(1);dsc=re.search(r'name="description" content="([^"]*)"',ix).group(1)
home={"@type":"WebPage","@id":D+"/#webpage","url":D+"/","name":html.unescape(ttl),"description":html.unescape(dsc),"isPartOf":{"@id":WEB_ID},"about":{"@id":ORG_ID}}
ld=json.dumps({"@context":"https://schema.org","@graph":[ORG,PER,WEB,home]},ensure_ascii=False)
ix=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:'<script type="application/ld+json">'+ld+'</script>',ix,count=1,flags=re.S)
open("index.html","w").write(ix)
print(len(PAGES),"pages;",len(arts),"articles; sitemap",len(urls),"urls")
