# Tejweb Studio: SEO / AEO / GEO audit and implementation report
Date: 2026-12-10. Domain: https://tejwebstudio.online. Everything below was checked with the scripts in `tools/` (static analysis). Nothing was measured in a real browser, in Google Search Console or in PageSpeed Insights.

## 1. Audit: what was found (before this round)
| Area | Finding |
|---|---|
| Structure | Home page + 6 static pages (about, Kolkata page, 3 service pages, 1 article). No blog index, no services hub, no question-and-answer page. |
| Content depth | Service/about pages were 217 to 302 words (thin). Only 1 article. |
| Crawlability | On the home page, services, pricing and process were drawn by JavaScript only, so a crawler that does not run scripts saw empty sections. Navigation used `#/` links, which are not separate pages. |
| Headings | Home page skipped heading levels (footer h4 after h2). |
| Redirects | No redirects for old addresses (`/services/...`, `/blog/...`), none for `index.html`, none for `www`. |
| Internal links | Pages linked to each other only through short "related" rows; no hub. |
| Metadata | Titles and descriptions unique and within length; canonicals correct on the live domain; Open Graph and Twitter tags present; share image is a plain placeholder. |
| Structured data | Valid JSON-LD, but organisation data was defined separately on each page. |
| Live site (checked by fetch) | HTTPS works; canonical points to tejwebstudio.online; the live build was `2026-11-28.1-leads`, so this round is not live yet. robots.txt, sitemap.xml and llms.txt could not be fetched from here. |
| Performance (static facts) | Static pages 10 to 15 KB (3 to 4 KB gzip); home page 74 KB (21 KB gzip). One render-blocking stylesheet (Google Fonts, with `display=swap` and preconnect); all scripts are deferred; no images above the fold. Core Web Vitals were not measured. |

## 2. Implemented
- **23 indexable URLs** (was 7): home, services hub, 7 service pages, Kolkata page, about, questions page, blog index and **10 articles** (see list below).
- **AEO:** `/website-development-questions` answers the six target questions directly, and honestly (no "best" or "cheapest" claims). Every page has visible FAQs with matching FAQPage data.
- **10 articles** from real customer problems: getting a small business website, cost in India, business vs e-commerce, choosing an agency, features every business website needs, how long it takes, redesign guide, landing page vs website, custom vs template, speed and SEO basics.
- **Structured data (one shared definition):** Organization + ProfessionalService (no address, area served Kolkata), Person (founder), WebSite, WebPage/AboutPage/CollectionPage, Service, Article, BreadcrumbList, ItemList, FAQPage. `LocalBusiness` is deliberately not used: no verified street address exists. `sameAs` is filled from `tools/profile.json` only when you add real profile URLs.
- **Home page for crawlers:** services, process, pricing and why-choose lists exist in plain HTML (JavaScript replaces them with the live, editable versions), plus a guides section and links to all new hubs. Footer headings fixed. Admin link marked `nofollow`.
- **Technical:** sitemap lists all 23 URLs; 301 redirects for the old `/services/...` and `/blog/...` addresses, `/index.html` and www to the main domain (`netlify.toml`); `llms.txt` generated from the same page list; robots.txt allows Googlebot, Bingbot, OAI-SearchBot, GPTBot and PerplexityBot and blocks only the admin login.
- **Validator** (`python3 tools/validate.py`): titles, descriptions, canonicals, Open Graph/Twitter tags, one h1, heading order, minimum content length (articles 450+ words), unsupported-claim lint, schema references, FAQ visibility, links, sitemap completeness, redirects, blog completeness.

## 3. Test results (all run, all passed)
`python3 tools/validate.py` (23 pages), `node tools/test_site.js`, `test_admin.js`, `test_attribution.js`, `test_chat.js`, `test_chat_ui.js`. These are script-level tests, not real-browser tests.

## 4. Remaining issues (need your information or an outside tool)
1. **No real projects, case studies or reviews are published.** This is the largest trust gap for both Google and AI answers. Add them in Admin > Portfolio and Reviews. Use `CASE-STUDY-TEMPLATE.md` to send me real case-study details.
2. **External references:** none exist yet. Add real public profile URLs (LinkedIn, Instagram, YouTube, Google Business Profile) to `tools/profile.json` and re-run `python3 tools/build_pages.py`.
3. **Google Business Profile:** only possible if you qualify (a service-area business can hide its address but Google still needs one). Do not create a fake office.
4. **Email address, founder photo, skills:** not provided, so not shown.
5. **Prices in static pages:** the cost/small-business pages and the home-page fallback quote the starting prices at the time of writing. If you change prices in Admin, update `PRICES` in `tools/content.py` and rebuild.
6. **Core Web Vitals and mobile layout:** not measured. Run PageSpeed Insights on the live pages.
7. **GPTBot:** allowed by default (training crawler). Change to `Disallow: /` in robots.txt if you prefer.
8. **Privacy / terms pages** still use `#/` addresses and cannot be indexed on their own.
9. **Nationwide claim:** pages say Tejweb Studio is based in Kolkata and can discuss projects with clients elsewhere. Confirm this matches how you work.

## 5. Check crawler access yourself (from your computer)
```
curl -I -A "Googlebot" https://tejwebstudio.online/
curl -I -A "Bingbot" https://tejwebstudio.online/
curl -I -A "OAI-SearchBot" https://tejwebstudio.online/
curl -I -A "GPTBot" https://tejwebstudio.online/
curl -I -A "PerplexityBot" https://tejwebstudio.online/
curl -I https://www.tejwebstudio.online/      # expect 301 to https://tejwebstudio.online/
curl -I http://tejwebstudio.online/           # expect 301 to https
curl -s https://tejwebstudio.online/robots.txt; curl -s https://tejwebstudio.online/sitemap.xml | head
```
All should return 200 (or the 301s above). A 403 means a firewall, CDN or bot-protection setting is blocking that crawler. If the domain goes through Cloudflare or similar, check its bot and AI-crawler settings. llms.txt does not guarantee AI visibility.

## 6. Next 90 days
**Days 1-7:** deploy the whole folder; run the curl checks; add the domain to Google Search Console (DNS verification) and Bing Webmaster Tools; submit the sitemap; run Rich Results Test and PageSpeed on home, one service page and one article.
**Days 8-30:** publish your first real projects (with screenshots and live links); invite genuine reviews from past clients; add real profile links to `profile.json`; set up Google Business Profile only if eligible; add a cookie notice if you rely on analytics.
**Days 31-60:** write 1 or 2 new guides a month from real customer questions; turn each real project into a case study page; fix anything PageSpeed flags; request indexing for new pages.
**Days 61-90:** in Search Console find queries with impressions but few clicks and improve those titles and descriptions; refresh prices and dates; ask for more genuine reviews; consider small hosted demo sites for the sectors you target (clearly labelled as demos).
No ranking or AI recommendation can be guaranteed. Measure monthly and improve one thing at a time.
