# How the website is built and published

The public website is **https://xenograph.org**. It is a static site generated from the records; nothing on it is
edited by hand, and the records win if a page and the records disagree.

## Build and check locally

```
pip install -r site/requirements.txt
python site/build_site.py        # writes build/site/ (gitignored), with the search index in build/site/pagefind/
python site/check_site.py        # builds into a temp folder and checks it; must report 0 problems
python site/check_site.py --checked-build build/site   # checks the build you already made (faster)
python site/check_site.py --changed-since origin/main  # seconds: only the pages of what you changed, one-page checks
```

The full check also prints the size of the build by kind (record pages, other pages, search index, API, data JSON, pictures) and warns, without failing, when the total passes 850 MB or the average record page passes 16 KB: GitHub Pages allows 1 GB per site.

`check_site.py` spreads the page checks over every CPU (`--jobs N` to choose; the output is the same for any N) and
runs Pagefind while it checks the pages. `--changed-since REF` (or `--files PATH...`) is the quick check to run before
each commit: it renders only the pages of the records changed since the merge base with REF (committed, uncommitted
and untracked), with no search index, and runs on them the checks that need one page alone: banned words, page
furniture (title, meta description, heading, canonical link, AI-agent box), JSON-LD, navigation and breadcrumbs, links
to record pages and to anchors on the rendered pages, private people's labels and `internal_notes` wording. What needs
the whole site (sitemaps, unique titles, links back, the search index, the API, links to browse pages) waits for the
full check. The auto-release pre-check runs it on every branch.

To try search locally, serve the folder over HTTP (search does not work from `file://`):
`python -m http.server 8000 --directory build/site`, then open http://localhost:8000/.

`site/build_site.py` options: `--out`, `--base-url`, `--repo-url`, `--release`, `--data`, `--no-search` (skip the
search index; the search box then says the index is unavailable). The base URL defaults to
`https://xenograph.org` (or `$XENOGRAPH_BASE_URL` when set) and is used only for absolute URLs: canonical links,
Open Graph tags, JSON-LD, `sitemap.xml`, `robots.txt` and `llms.txt`. Every link inside the site is root-relative
(`/records/...`), so the same build works on any host. `check_site.py` takes the same `--base-url` and fails if a
page's canonical link (or an `og:url`, where one is written) is not on the base URL, or if an in-page link hard-codes it.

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

## What the build generates for search engines and AI systems

All of it comes from the records on every build (`site/site_seo.py`, called by `site/build_site.py`); nothing is
edited by hand.

| File or feature | What it is |
|---|---|
| `/robots.txt` | Allows everything to every crawler, names Googlebot, Bingbot, Google-Extended, Applebot-Extended, GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, Claude-User, PerplexityBot and CCBot explicitly (each `Allow: /`), and links the sitemap. To change the list, edit `CRAWLERS` in `site/site_seo.py`. |
| `/sitemap.xml` | A sitemap index. The URLs are in `sitemap-site.xml` (home, indexes, topics, claims, collections, media), `sitemap-events.xml` (events, proceedings, narratives) and `sitemap-records.xml`, each split into `-1`, `-2` ... files once it passes 5,000 URLs (`SITEMAP_CHUNK`). Every page is listed except 404 and the pages of categories with no compiled events (both `noindex`). |
| `<title>` and meta description | On every page, unique: a title or description another page already uses gets the page's identifier added. Descriptions are cut at a word boundary near 200 characters. |
| Canonical and social tags | `<link rel="canonical">`, Open Graph `og:title`, `og:description`, `og:site_name` and the card image `/assets/og-image.png` (with its size and alt text), `og:type` `article` on narratives and write-ups (left out where it would be the default `website`), and `twitter:card` `summary_large_image`. Left out because the readers fall back by themselves: `twitter:title` / `description` / `image` (X reads the `og:` tags), `og:url` (the canonical link is the address) and `og:locale` `en_US` (the default). The image is drawn on every build by `site/make_og_image.py` (pure Python, logo + wordmark + the base URL's domain); binary files are not committed. |
| JSON-LD (schema.org) | Home: `Organization`, `WebSite` with a `SearchAction` (`/search/?q=`) and `Dataset` (licence CC BY 4.0; distributions: GitHub, Hugging Face, the JSON API, the search index). Events and proceedings: `Event` (name, start and end date, place from `region` or the proceeding's venue, organizer = the body that held it) plus a `Dataset` of its records; stubs say so. Narratives and source write-ups: `Article` (dates from git history, which is why the workflow checks out with `fetch-depth: 0`). Collections and the API page: `Dataset`. Topics, claims and records: `CreativeWork`. `Person` only on the page of a person with `public: true` (officials and public figures), never for private people or minors. Every page with a breadcrumb trail has a `BreadcrumbList`. To keep pages small, a node leaves out what the page already says: its `url` when it is the page itself, `version` (the release is in `citation`), a `description` equal to the meta description, the YAML copy in `encoding` (the page links it as `<link rel="alternate">`) and the last breadcrumb's `item`. There is no `ClaimReview` anywhere: the archive gives no verdicts, and `check_site.py` fails if one appears. |
| `/llms.txt` | AGENTS.md plus a site map, as before, now also linking llms-full.txt, the API and search. |
| `/llms-full.txt` | The expanded guide: what the archive is, the record types, where the data is, how to cite, AGENTS.md and SOURCING.md in full, then every topic (summary), claim (statement), collection, compiled event (description, page, JSON, narrative), proceeding and stub with its URLs. |
| `/search/` | The Pagefind search page (see "Navigation and search" above); `?q=` and the filters are kept in the URL. Linked from the main nav. |
| `/api/` | The read-only JSON API, below. |

## Read-only API

Static JSON files under `/api/v1/`, regenerated on every release. No key, GET only; GitHub Pages serves them with
`Access-Control-Allow-Origin: *`, so browsers, scripts and AI tools (the MCP server job builds on it) can read them
directly. Documented for people on https://xenograph.org/api/ and for machines in `/api/v1/openapi.json`
(OpenAPI 3.1).

| Path | Holds |
|---|---|
| `/api/index.json` | Which version is current (`v1`) and where its index is. |
| `/api/v1/index.json` | Release, counts, every endpoint, the OpenAPI path and the file-name rule. |
| `/api/v1/events.json` | Every event (encounters, proceedings, stubs): kind, status, category, region, ISO start and end, counts, page, `api` and `data` links. |
| `/api/v1/collections.json`, `topics.json`, `claims.json` | One row each with summary fields and links. |
| `/api/v1/reports.json`, `analyses.json`, `documents.json`, `people.json`, `context.json`, `links.json`, `sources.json` | One row per record. Documents carry availability, depth and `pages_read`; people carry `public`, role and agency; private people appear only by label. |
| `/api/v1/records/<file_id>.json` | One file per record: the record as in the repository, `cite_as`, page and YAML URLs, `cites` and `cited_by` (ID, type, fields), and the events, collections, topics and claims that hold or cite it. `file_id` is the record ID with every character outside `A-Z a-z 0-9 . _ -` replaced by `-` (`person:j-allen-hynek` -> `person-j-allen-hynek`), the same rule as the `/records/` pages. |
| `/api/v1/conflicts.json` | Every conflict (`cf-` ID) across events, collections, claims and topics, with its parent and page anchor; `open` counts the open ones. |
| `/api/v1/open-questions.json` | Every open question (`oq-` ID), the same way. |
| `/api/v1/search.json` | `fields: [id, type, title, text, page]` and one compact row per record, for client-side search by API users (the MCP servers use it; the site's own search is Pagefind). |
| `/api/v1/openapi.json` | The OpenAPI description of all of the above. |

The older per-event JSON with every member embedded stays where it was: `/data/events/<slug>.json`, likewise
`/data/collections/`, `/data/topics/`, `/data/claims/` and `/data/media.json`. The v1 index lists them too.

**Stability.** Every file carries `api_version` and the `release` it was built from. Paths and fields under
`/api/v1/` only grow: new fields and endpoints may be added, but nothing is renamed or removed. A change that would
break a client goes to `/api/v2/`, published beside v1, and `/api/index.json` names the current version. Record IDs
never change once published, so `records/<file_id>.json` URLs are permanent. `check_site.py` tests that every
endpoint and OpenAPI path exists, that each list holds exactly the records of its type, that there is one record
file per record, and that private people are shown only by label.

## Search engines: verification and submitting the sitemap

Site verification codes live in **`site/verification.yaml`**, one line each, all empty until set. An empty value
writes nothing. After editing, push to `main` (or run the Pages workflow by hand); the next build adds the code.

**Google Search Console** (https://search.google.com/search-console): Add property > **Domain** `xenograph.org`
verifies with a DNS `TXT` record at Cloudflare and needs nothing here. For a **URL-prefix** property
(`https://xenograph.org/`) use either method:

- *HTML tag*: copy the `content="..."` value of the tag Google shows into `google_site_verification: "..."`. The
  build adds `<meta name="google-site-verification">` to the home page.
- *HTML file*: put the file name Google gives you (like `google1234abcd.html`) in `google_html_file: "..."`. The
  build writes `/google1234abcd.html` with the content Google expects.

Then **Sitemaps** > submit `https://xenograph.org/sitemap.xml`.

**Bing Webmaster Tools** (https://www.bing.com/webmasters): easiest is **Import from Google Search Console** once
Google is verified. Otherwise add `https://xenograph.org/`, choose the XML file method, and copy the code inside
`<user>...</user>` of the BingSiteAuth.xml Bing offers into `bing_site_auth: "..."`. The build writes
`/BingSiteAuth.xml` and also the matching `<meta name="msvalidate.01">` tag on the home page, so either Bing method
works. Then submit the sitemap under **Sitemaps**. Bing's IndexNow is not used (a static site has no key endpoint to
ping from); the sitemap is enough.

`check_site.py` fails if a verification file is written while its setting is empty, and tests the file and tag
formats with dummy codes on every run.

## Deploy

`.github/workflows/pages.yml` runs on every push to `main` (releases land there) and on manual dispatch (Actions >
pages > Run workflow). It installs `site/requirements.txt`, builds the site and its search index with
`--base-url https://xenograph.org`, runs `check_site.py --checked-build` on that build (a failure stops the deploy, and the live site stays as it was), writes `CNAME` containing
`xenograph.org` into the build, uploads it with `actions/upload-pages-artifact` and deploys it with
`actions/deploy-pages`. Deployments are serialized by the `pages` concurrency group.

A preview copy hosted elsewhere is built with its own `--base-url` if its canonical links should point at itself;
leave the default so search engines treat xenograph.org as the original.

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
- https://xenograph.org/robots.txt, /llms-full.txt, /api/v1/index.json and /search/?q=dexter load.
- A page passes Google's Rich Results Test (https://search.google.com/test/rich-results) and the Schema.org
  validator (https://validator.schema.org/), and a shared link shows the card image.
