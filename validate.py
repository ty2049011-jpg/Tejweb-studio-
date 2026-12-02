"""Static checks: python3 tools/validate.py (run from repo root)."""
import re,json,glob,os,sys
D="https://tejwebstudio.online";bad=[];pages={"index.html":D+"/"}
for p in glob.glob("*.html"):
    if p not in ("index.html","admin.html","404.html"):pages[p]=D+"/"+p[:-5]
# DEPLOY GUARD: a second file called index.html (e.g. in a subfolder) can overwrite the home page when files are uploaded one by one
idx=[os.path.join(r,f) for r,_,fs in os.walk(".") for f in fs if f=="index.html"]
if idx!=["./index.html"]:bad.append("there must be exactly one index.html, at the root. Found: "+str(idx))
if 'name="tejweb-build"' not in open("index.html").read():bad.append("index.html lacks the tejweb-build marker")
nt=open("netlify.toml").read()
for p in pages:
    if p!="index.html" and f'from = "/{p[:-5]}"' not in nt:bad.append("netlify.toml lacks a clean-URL rewrite for "+p)
titles=[]
for p,url in pages.items():
    s=open(p).read();body=re.sub(r"<script.*?</script>|<style.*?</style>","",s,flags=re.S)
    g=lambda pat:re.findall(pat,s,re.S)
    t=g(r"<title>([^<]+)</title>");titles+=t
    if len(t)!=1 or len(t[0])>65:bad.append(f"{p}: title missing/too long")
    d=g(r'<meta name="description" content="([^"]*)"')
    if len(d)!=1 or not 60<=len(d[0])<=170:bad.append(f"{p}: meta description missing or not 60-170 chars")
    c=g(r'<link rel="canonical" href="([^"]+)"')
    if c!=[url]:bad.append(f"{p}: canonical {c} != {url}")
    for tag in ["og:title","og:description","og:url","og:image"]:
        if f'property="{tag}"' not in s:bad.append(f"{p}: missing {tag}")
    for tag in ["twitter:card","twitter:title","twitter:description","twitter:image"]:
        if f'name="{tag}"' not in s:bad.append(f"{p}: missing {tag}")
    if len(re.findall(r"<h1[ >]",body))!=1:bad.append(f"{p}: needs exactly one static h1")
    if "netlify.app" in s:bad.append(p+": netlify.app reference")
    if '<script src="/chat-widget.js" defer></script>' not in s:bad.append(p+": chat widget script tag missing")
    if '<script src="/attribution.js" defer></script>' not in s:bad.append(p+": attribution script tag missing")
    for im in re.findall(r"<img[^>]*>",body):
        if "alt=" not in im:bad.append(p+": img without alt")
    # JSON-LD: parse, ids resolve, no duplicate @id, no review/rating claims
    ids=set();refs=set();types=[]
    for j in g(r'<script type="application/ld\+json">(.*?)</script>'):
        try:data=json.loads(j)
        except Exception as e:bad.append(p+": bad JSON-LD "+str(e));continue
        if "AggregateRating" in j or '"Review"' in j:bad.append(p+": rating/review markup is not allowed")
        for n in data.get("@graph",[data]):
            if "@id" in n:
                if n["@id"] in ids:bad.append(p+": duplicate @id "+n["@id"])
                ids.add(n["@id"])
            types.append(json.dumps(n.get("@type")))
        refs|=set(re.findall(r'\{"@id": "([^"]+)"\}',j))
    for r in refs:
        if r not in ids:bad.append(f"{p}: JSON-LD reference to missing node {r}")
    # FAQPage questions must be visible on the page
    for q in re.findall(r'"@type": "Question", "name": "([^"]+)"',s):
        if q.replace("&","&amp;") not in s and q not in body:bad.append(f"{p}: FAQ question not visible: {q[:40]}")
    # internal links exist
    for h in re.findall(r'href="(/[^"#?]*)',body):
        if h=="/":continue
        t_=h.lstrip("/")
        if not(os.path.exists(t_) or os.path.exists(t_+".html") or os.path.exists(t_.rstrip("/")+"/index.html")):bad.append(f"{p}: broken link {h}")
    # same-page hash links resolve (index only)
    if p=="index.html":
        idset=set(re.findall(r'id="([^"]+)"',body));R={"start-project","privacy","terms","refunds"}
        for h in re.findall(r'href="#([^"]*)"',body):
            nm=h.split("?")[0]
            if not(h=="" or nm in idset or (nm.startswith("/") and nm[1:] in R|idset|{""})):bad.append("index.html: dead hash link #"+h)
        if re.search(r"(Placeholder bio|not added yet|98765)",s):bad.append("index.html: placeholder text left")
if len(set(titles))!=len(titles):bad.append("duplicate titles")
sm=open("sitemap.xml").read();locs=re.findall(r"<loc>([^<]+)</loc>",sm)
if sorted(locs)!=sorted(pages.values()):bad.append("sitemap URLs do not match pages: "+str(set(locs)^set(pages.values())))
rb=open("robots.txt").read()
for bot in ["Googlebot","Bingbot","OAI-SearchBot","GPTBot","PerplexityBot"]:
    if f"User-agent: {bot}" not in rb:bad.append("robots.txt missing "+bot)
if rb.count("Disallow: /admin.html")<6:bad.append("each robots group must disallow /admin.html")
if "Sitemap: "+D+"/sitemap.xml" not in rb:bad.append("robots sitemap line")
ll=open("llms.txt").read()
for u in re.findall(r"\((https://tejwebstudio\.online/[^)]*)\)",ll):
    if u!=D+"/" and u not in locs:bad.append("llms.txt links a URL not in sitemap: "+u)
for f in ["og-image.png","404.html","chat-widget.js","attribution.js"]:
    if not os.path.exists(f):bad.append("missing "+f)
print("ISSUES:" if bad else "all static checks passed ("+str(len(pages))+" pages)",*bad,sep="\n");sys.exit(1 if bad else 0)
