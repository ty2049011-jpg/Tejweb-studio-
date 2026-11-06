# Analytics and search tools setup (no codes are invented; you supply your own)

## Google Analytics 4
1. In GA4 create a property and a Web data stream for https://tejwebstudio.online, copy the Measurement ID (looks like G-XXXXXXXXXX).
2. Admin panel > Settings > Analytics: paste the ID and save. The site loads GA4 only when a valid ID is saved.
3. Open the site, then check GA4 > Reports > Realtime. If you serve visitors who need a cookie consent banner, add one before relying on analytics (not built yet).

## Google Search Console
1. Add property > Domain, enter tejwebstudio.online, and add the DNS TXT record Google gives you at your domain registrar (recommended, no code change).
2. Sitemaps > submit https://tejwebstudio.online/sitemap.xml.
3. URL Inspection > request indexing for the home page and the new pages.

## Bing Webmaster Tools
Sign in, choose Import from Google Search Console (or add the site and verify by DNS), then submit the same sitemap.

## Checks to run after deploying
- https://search.google.com/test/rich-results for each page URL
- https://pagespeed.web.dev for mobile Core Web Vitals
- View https://tejwebstudio.online/robots.txt and /llms.txt
