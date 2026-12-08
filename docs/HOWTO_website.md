# How the website is built and published

The public website is **https://xenograph.org**. It is a static site generated from the records; nothing on it is
edited by hand, and the records win if a page and the records disagree.

## Build and check locally

```
pip install -r site/requirements.txt
python site/build_site.py        # writes build/site/ (gitignored), with the search index in build/site/pagefind/
python site/check_site.py        # builds into a temp folder and checks it; must report 0 problems
python site/check_site.py --checked-build build/site   # checks the build you already made (faster)
```

To try search locally, serve the folder over HTTP (search does not work from `file://`):
`python -m http.server 8000 --directory build/site`, then open http://localhost:8000/.

`site/build_site.py` options: `--out`, `--base-url`, `--repo-url`, `--release`, `--data`, `--no-search` (skip the
search index; the search box then says the index is unavailable). The base URL defaults to
`https://xenograph.org` (or `$XENOGRAPH_BASE_URL` when set) and is used only for absolute URLs: canonical links,
Open Graph tags, JSON-LD, `sitemap.xml`, `robots.txt` and `llms.txt`. Every link inside the site is root-relative
(`/records/...`), so the same build works on any host. `check_site.py` takes the same `--base-url` and fails if a
page's canonical link or `og:url` is not on the base URL, or if an in-page link hard-codes it.

## Navigation and search

- **Top level** (every page, from `NAV` in `site/build_site.py`): Events, Topics, Claims, Government, Books & media,
  About, Data & API, Search, plus a search box in the header. On phones the menu folds behind a Menu button.
  Breadcrumbs run from Home on every other page.
- **Events** (`/events/`): compiled events by decade, by country and A to Z, with stubs kept apart; a page per
  decade (`/events/decades/1960s/`) and per country (`/events/countries/<country>/`). Countries are read from each
  event's `region` (or its title) by `site/places.py`, a small gazetteer; if a new event's place is not picked up,
  add the name there. The events page lists compiled events whose place was not recognised.
- **Event pages**: a sticky "On this page" table of contents (summary, reports, timeline, analyses, conflicts,
  drift, questions, sources) with the counts, related events (same topic, year, place and people) and previous / next
  by date (compiled events, stubs and proceedings each in their own sequence).
- **Government** (`/government/`) gathers hearings and briefings (`/proceedings/`) and collections (`/collections/`).
  **About** (`/about/`) is the method; **Data & API** (`/data/`) lists the JSON files, including `/data/ids.json`
  (every record ID with its page, title and type).
- **Categories** appear in navigation only when they hold a compiled (non-stub) encounter. The page of a category
  with only stubs still builds, but nothing links to it, it is `noindex` and it is left out of the sitemap and
  `llms.txt`; it appears by itself on the build after one of its events is compiled.
- **Search** is [Pagefind](https://pagefind.app/): after the pages are written, `build_site.py` runs it over the
  output (`python -m pagefind`, from the `pagefind` pip package; no Node needed), writing a static index to
  `/pagefind/`. `site/search.js` drives the header box (results as you type), the search page (`/search/?q=...`) and
  its filters: type, decade / year range, country or region, compiled event vs stub, and source depth (how far a
  document was read). A full record ID typed in any box goes straight to the record. Only pages built with a
  `search=` argument are indexed (records, events, stubs, topics, claims, collections, narratives, write-ups), not
  the index pages. Everything except search works without JavaScript.

URLs did not move with the navigation change: old home-page anchors (`/#events`, `/#categories`, `/#method`,
`/#for-ai-agents` ...) still land on the matching home section.

## Deploy

`.github/workflows/pages.yml` runs on every push to `main` (releases land there) and on manual dispatch (Actions >
pages > Run workflow). It installs `site/requirements.txt`, builds the site and its search index with
`--base-url https://xenograph.org`, runs `check_site.py --checked-build` on that build (a failure stops the deploy, and the live site stays as it was), writes `CNAME` containing
`xenograph.org` into the build, uploads it with `actions/upload-pages-artifact` and deploys it with
`actions/deploy-pages`. Deployments are serialized by the `pages` concurrency group.

The private preview on the archive host (https://xenograph.org) is a separate copy and keeps working: build it
with `--base-url https://xenograph.org` if its canonical links should point at itself, or leave the default
so search engines treat xenograph.org as the original.

## One-time repository setting

In the GitHub repository: **Settings > Pages**

1. **Build and deployment > Source: GitHub Actions.**
2. **Custom domain: `xenograph.org`**, then Save. GitHub checks the DNS records below.
3. When the certificate has been issued (the page says so; it can take up to about an hour after DNS resolves),
   tick **Enforce HTTPS**.

Optionally verify the domain for the organization (organization Settings > Pages > Add a domain), which stops anyone
else's Pages site from claiming it; GitHub gives a `TXT` record to add.

## DNS (Cloudflare)

The domain is registered at Cloudflare Registrar and its DNS is on Cloudflare. Records for the apex and `www`:

| Type | Name | Content | Proxy |
|---|---|---|---|
| A | `@` (xenograph.org) | 185.199.108.153 | DNS only |
| A | `@` | 185.199.109.153 | DNS only |
| A | `@` | 185.199.110.153 | DNS only |
| A | `@` | 185.199.111.153 | DNS only |
| AAAA | `@` | 2606:50c0:8000::153 | DNS only |
| AAAA | `@` | 2606:50c0:8001::153 | DNS only |
| AAAA | `@` | 2606:50c0:8002::153 | DNS only |
| AAAA | `@` | 2606:50c0:8003::153 | DNS only |
| CNAME | `www` | connorhub-labs.github.io | DNS only |

These are GitHub Pages' published addresses
([GitHub docs: managing a custom domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site));
check them there before adding. GitHub redirects `www.xenograph.org` to `xenograph.org` once both resolve.

Keep the records **DNS only** (grey cloud) while GitHub issues the certificate: with the Cloudflare proxy on, GitHub
cannot see its own addresses and the certificate request fails. Once **Enforce HTTPS** is on, the proxy may be turned
on if wanted; in that case set Cloudflare SSL/TLS to **Full (strict)** (Flexible causes a redirect loop). Leaving it
off is simplest. Delete any parking or default records Cloudflare created for the apex or `www` first.

## Checking after a deploy

- The Actions run for `pages` is green and its deploy step links the site.
- https://xenograph.org/ loads with a valid certificate; http:// and www. redirect to it.
- https://xenograph.org/llms.txt and /sitemap.xml list `https://xenograph.org/...` URLs.
