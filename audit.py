"""Static audit of every public page: python3 tools/audit.py  (run from repo root)"""
import re,glob,gzip,json,os,collections
pages=["index.html"]+sorted(p for p in glob.glob("*.html") if p not in("index.html","admin.html","404.html"))
url=lambda p:"/" if p=="index.html" else "/"+p[:-5]
strip=lambda s:re.sub(r"<script.*?</script>|<style.*?</style>","",s,flags=re.S)
inl=collections.Counter()
for p in pages:
    for h in set(re.findall(r'href="(/[a-z0-9\-]*)["#?]',strip(open(p).read()))):
        if h!=url(p):inl[h]+=1
print("URL | KB | gzKB | title | desc | words | headings | links in | schema types")
for p in pages:
    s=open(p).read();b=strip(s)
    hs=[int(x) for x in re.findall(r"<h([1-6])[ >]",b)];skip=any(y-x>1 for x,y in zip(hs,hs[1:]))
    ty=set()
    for j in re.findall(r'ld\+json">(.*?)</script>',s,re.S):
        d=json.loads(j)
        for n in d.get("@graph",[d]):ty.update([n["@type"]] if isinstance(n["@type"],str) else n["@type"])
    print(" | ".join(map(str,[url(p),len(s.encode())//1024,len(gzip.compress(s.encode()))//1024,len(re.search(r"<title>([^<]*)",s).group(1)),len(re.search(r'name="description" content="([^"]*)"',s).group(1)),len(re.sub(r"<[^>]+>"," ",b).split()),"H-SKIP" if skip else "ok",inl[url(p)],",".join(sorted(ty))])))
