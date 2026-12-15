# Site templates

The website's markup lives here as [Jinja2](https://jinja.palletsprojects.com/) templates. Python (`site/build_site.py`,
`site/browse.py`, `site/site_seo.py`) reads the records, works out what each page says and hands a template plain
data; the template decides how it looks. A redesign is mostly edits in this folder and in `site/site.css`.

## Look (tokens) or layout (templates)?

| You want to change | Edit |
|---|---|
| colours, fonts, corner radius | the CSS variables in `:root` at the top of `site/site.css` (`--teal`, `--ground`, `--f-head`, `--r` ...) |
| sizes, spacing, how a block lays out | the rule for its class in `site/site.css` |
| what a page contains, the order of its sections, which elements wrap what | the page's template below |
| something that appears on every page (header, footer, meta tags) | `base.html`, `partials/header.html`, `partials/footer.html` |
| a small piece used in many places (badge, record link, card) | its macro in `macros/` |

Class names are the contract between templates and CSS: keep them when moving markup around.

## Where each page's layout lives

| Page | Template |
|---|---|
| every page (`<head>`, header, footer, cite panel) | `base.html`, `partials/header.html`, `partials/footer.html`, `partials/cite_panel.html`, `partials/search_tags.html` |
| home | `pages/home.html` |
| case (event) page, its narrative, short entries, hearings and briefings | `pages/event.html`, `pages/event_narrative.html`, `pages/stub.html`; sections in `partials/event_*.html` and `macros/event.html` |
| case lists: `/events/`, decades, categories, kinds, `/stubs/`, `/proceedings/`, `/government/` | `pages/events.html`, `hub_browse.html`, `categories.html`, `kinds.html`, `stubs.html`, `proceedings.html`, `government.html`; cards in `macros/cards.html` |
| file collections | `pages/collections.html`, `pages/collection.html`, `pages/collection_narrative.html`; `macros/collection.html` |
| topics and claims | `pages/topics.html`, `topic.html`, `claims.html`, `claim.html`; `macros/claim.html` |
| records (document, report, person, analysis ...), the records index, Books and media, source write-ups | `pages/record.html`, `records.html`, `media.html`, `source_writeup.html`; `macros/record.html`, `partials/record_*.html` |
| years, countries, Project Blue Book hub, year pages, case listing pages | `pages/years.html`, `year.html`, `countries.html`, `country.html`, `bluebook*.html`; `macros/browse.html`, `partials/browse_*.html`, `partials/bluebook_case.html` |
| search, about (method), data, API, 404 | `pages/search.html`, `about.html`, `data.html`, `api.html`, `404.html` |

Shared small pieces are in `macros/ui.html` (search box, breadcrumbs, badges, record links, verdict boxes).
Page-type templates start with `{% extends "base.html" %}` and fill `{% block body %}`; `base.html` also has blocks
`meta`, `head`, `content` and `scripts`.

## How the pieces fit

- `Site.page(path, title, desc, body, template="pages/x.html", page_ctx={...})` writes a page. The template gets
  `page_ctx` plus the page basics (`title`, `description`, `url`, `release`, `nav`, `search`, ...; see `Site.page`).
- Inside a template the whole `Site` object is `site`: `site.rec_link(id)`, `site.rec_url(id)`, `site.doc_badge(id)`.
  Filters: `clip`, `plural`, `human_date`. Globals: `DOT` (the dot separator), `SEP`.
- **Autoescape is on.** Record text is escaped for you. Only HTML that Python or a macro already built (an `Html` value from
  `site/templating.py`, or a variable you pipe through `|safe`) is written as is. Never pass pre-escaped text into a template.
- Undefined variables are an error (`StrictUndefined`), so a typo in a template fails the build instead of printing nothing.
  Optional keys of a record: use `rec.get("key")`.
- Whitespace between inline elements shows on the page (`</a> <span>` is a space). Keep it when you reformat.

## Examples

**Change the look: a new accent colour.** In `site/site.css`, change `--teal: #0E6B60;` (and `--teal-h`, `--teal-tint`,
`--teal-ink` for hover and tints). Nothing else.

**Change the layout: put the cite panel above the page footer text, or add a banner to every page.** Edit
`base.html`: the `<main>` is in `{% block content %}`; add your `<div class="banner">` before `{% include "partials/header.html" %}`'s
following block, and style `.banner` in `site/site.css`.

**Change a repeated piece: show the evaluation badge before the title in event cards.** Open `macros/cards.html`, find the
`event_card` macro, and move the `{{ ... }}` badge line above the `<h3>`. Every list that shows event cards (home, decade
pages, categories, collections) changes at once.

## Checking a change

    pip install -r site/requirements.txt
    python site/build_site.py --out build/site --no-search
    python site/check_site.py

To confirm a refactor did not change the output, build before and after into two folders and compare them with whitespace
collapsed (a page-by-page diff after `re.sub(r"\s+", " ", html)`).
