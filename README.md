# Axebelk Marketing Landing Page

Live: https://apps.axebelk.com/

Static single-page site (index.html). Edit the APPS array in index.html to add/remove Play Store apps.

## Build (SEO / static generation)
`index.html` is hand-edited. Everything else is generated:

```
python3 tools/scrape_play.py   # optional: refresh Play Store descriptions + screenshots -> tools/apps_data.json
python3 tools/build.py         # regenerates app grid, /apps/*, /privacy/, sitemap.xml, robots.txt, llms.txt, JSON-LD
```
Commit the generated files. To add an app: add it to `APPS` in `tools/scrape_play.py`, add its icon to `assets/icons/`, run both scripts.
Tracking: the Meta Pixel loads only after the visitor accepts the cookie banner (`assets/consent.js`).
